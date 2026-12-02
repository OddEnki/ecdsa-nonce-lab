"""严格校验：SEC2 标准向量、签名方程独立验算、JSON 往返、篡改拒绝。"""
import json
import secrets

from app.core.curve import G, N, scalar_mul
from app.core.ecdsa import msg_hash, public_key, sign, verify
from app.core.nonce_reuse import detect_reuse, recover_private_key


def test_secp256k1_known_vectors():
    """SEC2 标准测试向量：2G、3G 的精确坐标（黄金标准）。"""
    G2 = (0xC6047F9441ED7D6D3045406E95C07CD85C778E4B8CEF3CA7ABAC09B95C709EE5,
          0x1AE168FEA63DC339A3C58419466CEAEEF7F632653266D0E1236431A950CFE52A)
    G3 = (0xF9308A019258C31049344F85F89D5229B531C845836F99B08601F113BCE036F9,
          0x388F7B0F632DE8140FE337E62A37F3566500A99934C2231B6CB9FD7584B8E672)
    p2, p3 = scalar_mul(2, G), scalar_mul(3, G)
    assert (p2.x, p2.y) == G2, "2G 坐标与 SEC2 标准不符"
    assert (p3.x, p3.y) == G3, "3G 坐标与 SEC2 标准不符"
    assert scalar_mul(N, G) is None


def test_signature_equation_independent_check():
    """绕过 verify 函数，直接验算 s*k ≡ z + r*d (mod n)。"""
    for _ in range(20):
        d = secrets.randbelow(N - 1) + 1
        k = secrets.randbelow(N - 1) + 1
        z = msg_hash(secrets.token_bytes(16))
        r, s = sign(z, d, k)
        assert s * k % N == (z + r * d) % N, "签名方程不成立"
        assert verify(z, (r, s), public_key(d))


def test_end_to_end_json_roundtrip():
    """生成 100 条含 1 对复用的样本 -> JSON 往返 -> 检测 -> 恢复 -> 真公钥验签。"""
    d, k = secrets.randbelow(N - 1) + 1, secrets.randbelow(N - 1) + 1
    samples = []
    for i in range(100):
        z = msg_hash(f"m{i}".encode())
        kk = k if i in (3, 77) else secrets.randbelow(N - 1) + 1
        r, s = sign(z, d, kk)
        samples.append({"r": hex(r), "s": hex(s), "msg_hex": f"m{i}".encode().hex()})

    blob = json.dumps(samples)
    loaded = json.loads(blob)
    for item in loaded:
        item["r"] = int(item["r"], 16)
        item["s"] = int(item["s"], 16)

    pairs = detect_reuse(loaded)
    assert len(pairs) >= 1
    d_rec, k_rec = recover_private_key(loaded[pairs[0][0]], loaded[pairs[0][1]])
    assert d_rec == d and k_rec == k
    z = msg_hash(b"final-check")
    r, s = sign(z, d_rec, secrets.randbelow(N - 1) + 1)
    assert verify(z, (r, s), public_key(d)), "恢复私钥的签名未被真公钥验证"


def test_tampered_signature_rejected():
    d = secrets.randbelow(N - 1) + 1
    z = msg_hash(b"tamper")
    r, s = sign(z, d, secrets.randbelow(N - 1) + 1)
    Q = public_key(d)
    assert verify(z, (r, s), Q)
    assert not verify(z, (r, (s + 1) % N), Q), "篡改 s 后仍验签通过"
    assert not verify(msg_hash(b"other"), (r, s), Q), "篡改消息后仍验签通过"
