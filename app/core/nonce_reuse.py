"""检测 ECDSA nonce 重用，并从两条同 k 签名恢复私钥。"""
from .curve import G, N, scalar_mul
from .ecdsa import msg_hash


def get_z(sig):
    """从样本中取摘要 z：优先用 z 字段，否则用 msg_hex 计算 SHA-256。"""
    if "z" in sig:
        return int(sig["z"]) % N
    if "msg_hex" in sig:
        return msg_hash(bytes.fromhex(sig["msg_hex"])) % N
    if "msg" in sig and isinstance(sig["msg"], bytes):
        return msg_hash(sig["msg"]) % N
    raise ValueError("样本缺少 z 或 msg_hex 字段")


def detect_reuse(signatures):
    """按 r 分组检测重用，返回所有重用对的下标 [(i, j), ...]。"""
    groups = {}
    pairs = []
    for idx, sig in enumerate(signatures):
        r = sig["r"]
        if r in groups:
            for prev in groups[r]:
                pairs.append((prev, idx))
            groups[r].append(idx)
        else:
            groups[r] = [idx]
    return pairs


def recover_private_key(sig1, sig2):
    """从两条使用同一 nonce 的签名恢复 (d, k)。

    推导：s1*k = z1 + r*d, s2*k = z2 + r*d (mod n)
    两式相减 => k = (z1-z2)/(s1-s2) mod n
    再代回  => d = (s1*k - z1)/r mod n
    """
    r1, r2 = sig1["r"], sig2["r"]
    if r1 != r2:
        raise ValueError("r 不同，不是 nonce 重用")
    z1, z2 = get_z(sig1), get_z(sig2)

    # 枚举符号，兼容低-s 规范化带来的 s 取负
    for t1 in (1, -1):
        for t2 in (1, -1):
            s1 = int(sig1["s"]) * t1 % N
            s2 = int(sig2["s"]) * t2 % N
            denom = (s1 - s2) % N
            if denom == 0:
                continue
            try:
                k = (z1 - z2) * pow(denom, -1, N) % N
                d = (s1 * k - z1) * pow(r1, -1, N) % N
            except ValueError:
                continue
            # 用 r 反推验证 k 是否正确
            if scalar_mul(k, G).x % N == r1 % N and 1 <= d < N:
                return d, k
    raise ValueError("恢复失败：签名可能不是同一 nonce，或消息相同")
