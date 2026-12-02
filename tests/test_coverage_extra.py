"""补充边界分支：点运算特殊情况、验签非法输入、异常路径。"""
import pytest

from app.core.curve import G, N, P, Point, inv, point_add, point_double, scalar_mul
from app.core.ecdsa import msg_hash, public_key, verify
from app.core.nonce_reuse import get_z, recover_private_key


def test_curve_edge_cases():
    assert "Point(" in repr(G)                      # __repr__
    assert point_add(None, G) == G                  # p1 is None
    assert point_add(G, None) == G                  # p2 is None
    assert point_add(G, Point(G.x, (-G.y) % P)) is None  # P + (-P) = O
    assert point_add(G, G) == point_double(G)       # 同点 -> 倍点
    assert point_double(None) is None               # 倍点 None
    assert scalar_mul(0, G) is None                 # 0*G
    assert scalar_mul(5, None) is None              # k*O
    assert inv(2) * 2 % P == 1                      # 模逆


def test_verify_rejects_invalid_range():
    Q = public_key(12345)
    z = msg_hash(b"test")
    for bad in ((0, 1), (1, 0), (N, 1), (1, N)):
        assert not verify(z, bad, Q)


def test_get_z_missing_fields():
    with pytest.raises(ValueError):
        get_z({})


def test_recover_r_mismatch():
    with pytest.raises(ValueError):
        recover_private_key({"r": 1, "s": 2, "z": 3},
                            {"r": 4, "s": 5, "z": 6})
