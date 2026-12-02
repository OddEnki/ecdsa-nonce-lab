"""ECDSA nonce 安全检测工具 REST API。"""
from flask import Blueprint, jsonify, request

from app.core.lattice import lattice_recover
from app.core.nonce_reuse import detect_reuse, recover_private_key

app = Blueprint("api", __name__)


def _to_int(v):
    if isinstance(v, int):
        return v
    if isinstance(v, str):
        return int(v, 16) if v.lower().startswith("0x") else int(v)
    raise ValueError(f"无法解析整数: {v!r}")


def _parse_sigs(payload):
    if not isinstance(payload, list):
        raise TypeError("请求体必须是签名数组")
    out = []
    for item in payload:
        sig = {"r": _to_int(item["r"]), "s": _to_int(item["s"])}
        if "z" in item:
            sig["z"] = _to_int(item["z"])
        elif "msg_hex" in item:
            sig["msg_hex"] = item["msg_hex"]
        else:
            raise ValueError("每个样本必须含 z 或 msg_hex")
        if "k_high" in item:
            sig["k_high"] = _to_int(item["k_high"])
        out.append(sig)
    return out


def _err(msg, code):
    return jsonify({"error": msg, "code": code}), code


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "ecdsa-nonce-lab"})


@app.post("/api/detect")
def detect():
    try:
        sigs = _parse_sigs(request.get_json(force=True))
    except (ValueError, KeyError, TypeError) as e:
        return _err(f"样本格式错误: {e}", 400)
    pairs = detect_reuse(sigs)
    return jsonify({"reuse_pairs": pairs, "count": len(pairs)})


@app.post("/api/recover")
def recover():
    try:
        sigs = _parse_sigs(request.get_json(force=True))
        if len(sigs) < 2:
            return _err("至少需要两条签名", 422)
        d, k = recover_private_key(sigs[0], sigs[1])
    except (ValueError, KeyError, TypeError) as e:
        return _err(str(e), 422)
    return jsonify({"private_key": hex(d), "nonce": hex(k)})


@app.post("/api/lattice")
def lattice():
    try:
        body = request.get_json(force=True)
        sigs = _parse_sigs(body["signatures"])
        bits = int(body.get("leak_bits", 4))
    except (ValueError, KeyError, TypeError) as e:
        return _err(f"请求格式错误: {e}", 400)
    try:
        d = lattice_recover(sigs, bits)
    except ValueError as e:
        return _err(str(e), 422)
    return jsonify({"private_key": hex(d), "leak_bits": bits})


@app.post("/api/stats")
def stats_api():
    """量化实验：样本数-成功率与签名数-恢复率。"""
    try:
        body = request.get_json(force=True) or {}
        bits_list = tuple(int(x) for x in body.get("bits_list", [8, 16, 32, 64, 128, 170, 200]))
        m_list = tuple(int(x) for x in body.get("m_list", [5, 8, 10, 12, 16, 20]))
        trials = int(body.get("trials", 10))
        ns = tuple(int(x) for x in body.get("ns", [10, 20, 50, 100]))
        reuse_trials = int(body.get("reuse_trials", 20))
    except (ValueError, TypeError) as e:
        return _err(f"参数错误: {e}", 400)

    from app.core import stats as stats_mod

    stats_mod.RESULTS = "results/web"  # 写到子目录，不覆盖已有交付 CSV
    lattice_rows = stats_mod.lattice_experiment(bits_list, m_list, trials)
    reuse_rows = stats_mod.reuse_experiment(ns, reuse_trials)
    return jsonify({
        "lattice": lattice_rows,
        "reuse": reuse_rows,
        "theory_bound": {str(m): round(256 * (m - 1) / (m + 1), 1) for m in m_list},
    })
