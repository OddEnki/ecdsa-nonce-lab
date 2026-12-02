"""格攻击严格校验：真值比对 + 公钥一致 + 签名验签 + 负向测试 + 基准。"""
import secrets
import time

import pytest

from app.core.curve import N
from app.core.ecdsa import public_key, sign, verify
from app.core.lattice import lattice_recover, make_partial_samples


def _assert_full_match(d, m, bits, seed):
    samples = make_partial_samples(d, m, bits, seed=seed)
    got = lattice_recover(samples, bits)

    # 校验 1：私钥精确相等
    assert got == d, "私钥不相等"

    # 校验 2：公钥点完全一致
    assert public_key(got) == public_key(d), "公钥不一致"

    # 校验 3：用恢复的 d 重新签名，必须由真公钥验签通过
    Q_true = public_key(d)
    for s in samples[:5]:
        z = s["z"]
        k2 = secrets.randbelow(N - 1) + 1
        sig = sign(z, got, k2)
        assert verify(z, sig, Q_true), "恢复私钥的签名未被真公钥验证"

    return got


def test_multiple_secrets_and_bits():
    """多组随机私钥 × 多种泄露位数 × 多种样本数。"""
    combos = [(4, 10), (4, 12), (4, 16),
              (8, 12), (8, 16), (8, 20),
              (12, 16), (12, 20)]
    for bits, m in combos:
        for _ in range(3):
            d = secrets.randbelow(N - 1) + 1
            _assert_full_match(d, m, bits, seed=None)


def test_negative_mixed_keys():
    """混合两个私钥的样本，不应恢复出任一真私钥。"""
    d1 = secrets.randbelow(N - 1) + 1
    d2 = secrets.randbelow(N - 1) + 1
    while d2 == d1:
        d2 = secrets.randbelow(N - 1) + 1
    mixed = make_partial_samples(d1, 8, 4, seed=1)[:4] + \
            make_partial_samples(d2, 8, 4, seed=2)[:4]
    try:
        got = lattice_recover(mixed, 4)
        assert got not in (d1, d2), "混合样本不应恢复出任一真私钥"
    except ValueError:
        pass  # 拒绝恢复也是正确行为


def test_negative_tampered():
    """篡改 k_high 后不应恢复出真私钥。"""
    d = secrets.randbelow(N - 1) + 1
    samples = make_partial_samples(d, 12, 4, seed=3)
    samples[5]["k_high"] ^= 1
    try:
        got = lattice_recover(samples, 4)
        assert got != d, "篡改样本竟然恢复了真私钥"
    except ValueError:
        pass


def test_insufficient_samples():
    """样本数不足时必须抛错。"""
    d = secrets.randbelow(N - 1) + 1
    with pytest.raises(ValueError):
        lattice_recover(make_partial_samples(d, 2, 4, seed=4), 4)


def test_benchmark(capsys):
    """记录不同参数下的耗时，供 P8 基准表使用。"""
    d = secrets.randbelow(N - 1) + 1
    for bits, m in [(4, 12), (8, 12), (8, 20), (12, 20)]:
        samples = make_partial_samples(d, m, bits, seed=5)
        t0 = time.perf_counter()
        got = lattice_recover(samples, bits)
        dt = time.perf_counter() - t0
        assert got == d
        print(f"benchmark bits={bits} m={m}: {dt:.3f}s")
    cap = capsys.readouterr()
    print(cap.out)
