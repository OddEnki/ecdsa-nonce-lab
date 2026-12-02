"""API 层单元测试。"""
import secrets

from app.core.curve import N
from app.core.ecdsa import msg_hash, sign
from run import create_app


def _client():
    return create_app().test_client()


def _make_sigs():
    d, k = secrets.randbelow(N - 1) + 1, secrets.randbelow(N - 1) + 1
    out = []
    for i in range(2):
        m = f"m{i}".encode()
        r, s = sign(msg_hash(m), d, k)
        out.append({"r": hex(r), "s": hex(s), "msg_hex": m.hex()})
    return d, out


def test_health():
    assert _client().get("/api/health").json["status"] == "ok"


def test_detect_and_reuse():
    _, sigs = _make_sigs()
    res = _client().post("/api/detect", json=sigs)
    assert res.status_code == 200
    assert res.json["count"] == 1


def test_recover():
    d, sigs = _make_sigs()
    res = _client().post("/api/recover", json=sigs)
    assert res.json["private_key"] == hex(d)


def test_lattice():
    from app.core.lattice import make_partial_samples
    d = secrets.randbelow(N - 1) + 1
    sigs = make_partial_samples(d, 12, 4, seed=42)
    body = {"signatures": sigs, "leak_bits": 4}
    res = _client().post("/api/lattice", json=body)
    assert res.status_code == 200
    assert "private_key" in res.json


def test_bad_requests():
    c = _client()
    assert c.post("/api/recover", json={}).status_code in (400, 422)
    assert c.post("/api/recover", json=[{"r": "0x1"}]).status_code in (400, 422)
    assert c.post("/api/lattice", json={}).status_code == 400


def test_int_conversion():
    from app.api.server import _to_int
    assert _to_int(255) == 255
    assert _to_int("0xff") == 255
    assert _to_int("10") == 10
