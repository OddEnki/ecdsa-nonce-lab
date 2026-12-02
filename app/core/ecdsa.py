"""ECDSA 签名/验签与消息哈希。"""
import hashlib

from .curve import G, N, Point, point_add, scalar_mul


def msg_hash(msg: bytes) -> int:
    """SHA-256 摘要转整数 z。"""
    return int.from_bytes(hashlib.sha256(msg).digest(), "big")


def public_key(d: int) -> Point:
    return scalar_mul(d, G)


def sign(z: int, d: int, k: int):
    """用私钥 d 和随机数 k 对摘要 z 签名，返回 (r, s)。"""
    r = scalar_mul(k, G).x % N
    if r == 0:
        raise ValueError("r == 0，请更换 k")
    s = pow(k, -1, N) * (z + r * d) % N
    if s == 0:
        raise ValueError("s == 0，请更换 k")
    return r, s


def verify(z: int, sig, Q: Point) -> bool:
    """验签：sig=(r,s)，Q 为公钥点。"""
    r, s = sig
    if not (1 <= r < N and 1 <= s < N):
        return False
    w = pow(s, -1, N)
    u1 = z * w % N
    u2 = r * w % N
    R = point_add(scalar_mul(u1, G), scalar_mul(u2, Q))
    return R is not None and R.x % N == r
