"""secp256k1 曲线参数与点运算（纯 Python，零依赖）。"""

P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
A = 0
B = 7
GX = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
GY = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141


class Point:
    """椭圆曲线点；None 表示无穷远点 O。"""

    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __eq__(self, other):
        return isinstance(other, Point) and self.x == other.x and self.y == other.y

    def __repr__(self):
        return f"Point({hex(self.x)}, {hex(self.y)})"


G = Point(GX, GY)


def inv(a, m=P):
    """模逆元，a 必须可逆。"""
    return pow(a, -1, m)


def point_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    if p1.x == p2.x:
        if (p1.y + p2.y) % P == 0:
            return None
        return point_double(p1)
    lam = (p2.y - p1.y) * inv(p2.x - p1.x) % P
    x3 = (lam * lam - p1.x - p2.x) % P
    y3 = (lam * (p1.x - x3) - p1.y) % P
    return Point(x3, y3)


def point_double(p):
    if p is None or p.y == 0:
        return None
    lam = (3 * p.x * p.x + A) * inv(2 * p.y) % P
    x3 = (lam * lam - 2 * p.x) % P
    y3 = (lam * (p.x - x3) - p.y) % P
    return Point(x3, y3)


def scalar_mul(k, p):
    """k*P，double-and-add。"""
    k %= N
    if k == 0 or p is None:
        return None
    result = None
    addend = p
    while k:
        if k & 1:
            result = point_add(result, addend)
        addend = point_double(addend)
        k >>= 1
    return result
