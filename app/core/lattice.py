"""格攻击：nonce 低位泄露时通过 HNP + LLL 恢复私钥。"""
import random

from fpylll import LLL, IntegerMatrix

from .curve import N
from .ecdsa import sign
from .nonce_reuse import get_z


def make_partial_samples(d, count, leak_bits, seed=None):
    """生成已知私钥 d 的样本，nonce 低 leak_bits 位未知，高位给出。"""
    rng = random.Random(seed)
    out = []
    for _ in range(count):
        k = rng.randrange(1, N)
        z = rng.randrange(1, N)
        r, s = sign(z, d, k)
        out.append({"r": r, "s": s, "z": z, "k_high": k >> leak_bits})
    return out


def lattice_recover(signatures, leak_bits):
    """从带高位信息的签名中恢复私钥 d，失败抛 ValueError。"""
    m = len(signatures)
    if m < 3:
        raise ValueError("至少需要 3 条签名")

    S = 1 << (256 - leak_bits)
    ts, cs = [], []
    for sig in signatures:
        r, s = sig["r"], sig["s"]
        z = get_z(sig)
        a = int(sig["k_high"]) << leak_bits
        inv_s = pow(s, -1, N)
        ts.append((r * inv_s) % N)
        cs.append((z * inv_s - a) % N)

    rows = []
    for i in range(m):
        row = [0] * (m + 2)
        row[i] = N * S
        rows.append(row)
    rows.append([t * S for t in ts] + [1, 0])
    rows.append([c * S for c in cs] + [0, S])

    A = IntegerMatrix.from_matrix(rows)
    LLL.reduction(A)

    bound = 1 << leak_bits
    for i in range(A.nrows):
        row = [A[i][j] for j in range(A.ncols)]
        if abs(row[m + 1]) != S:
            continue
        sign = 1 if row[m + 1] > 0 else -1
        d = (sign * row[m]) % N
        if not (1 <= d < N):
            continue
        # 人工复现验证：所有 x_i 必须落在 [0, 2^b)
        if all(0 <= (ts[j] * d + cs[j]) % N < bound for j in range(m)):
            return d
    raise ValueError("LLL 未找到私钥：尝试增加样本数或减小 leak_bits")
