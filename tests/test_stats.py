"""量化实验模块的单元测试。"""
import secrets

from app.core.curve import N
from app.core.ecdsa import msg_hash, sign
from app.core.lattice import lattice_recover, make_partial_samples
from app.core.nonce_reuse import detect_reuse, recover_private_key


def test_lattice_small_case_is_deterministic():
    """bits=2, m=12 远低于理论上限，应稳定成功。"""
    for _ in range(5):
        d = secrets.randbelow(N - 1) + 1
        s = make_partial_samples(d, 12, 2, seed=None)
        assert lattice_recover(s, 2) == d


def test_lattice_hard_case_fails():
    """bits=200, m=5 超出理论上限 170，不应成功。"""
    d = secrets.randbelow(N - 1) + 1
    s = make_partial_samples(d, 5, 200, seed=None)
    try:
        assert lattice_recover(s, 200) != d
    except ValueError:
        pass


def test_reuse_detection_and_recovery():
    """100 条签名含一对复用，必须检测并恢复。"""
    d, k = secrets.randbelow(N - 1) + 1, secrets.randbelow(N - 1) + 1
    sigs = []
    for i in range(100):
        z = msg_hash(f"m{i}".encode())
        r, s = sign(z, d, k if i in (0, 50) else secrets.randbelow(N - 1) + 1)
        sigs.append({"r": r, "s": s, "z": z})
    pairs = detect_reuse(sigs)
    assert pairs
    d_rec, _ = recover_private_key(sigs[pairs[0][0]], sigs[pairs[0][1]])
    assert d_rec == d
