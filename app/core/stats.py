"""量化实验：nonce 复用攻击与格攻击的样本数-成功率关系。"""
import csv
import os
import secrets
import time

from .curve import N
from .ecdsa import msg_hash, sign
from .lattice import lattice_recover, make_partial_samples
from .nonce_reuse import detect_reuse, recover_private_key

RESULTS = "results"


def ensure_results():
    os.makedirs(RESULTS, exist_ok=True)


def lattice_experiment(bits_list=(2, 4, 6, 8, 10, 12),
                       m_list=(5, 8, 10, 12, 16, 20), trials=20):
    """对每个 (bits, m) 跑 trials 次，统计成功率与平均耗时。"""
    ensure_results()
    rows = []
    for bits in bits_list:
        for m in m_list:
            ok, total_time = 0, 0.0
            for _ in range(trials):
                d = secrets.randbelow(N - 1) + 1
                samples = make_partial_samples(d, m, bits, seed=None)
                t0 = time.perf_counter()
                try:
                    if lattice_recover(samples, bits) == d:
                        ok += 1
                except ValueError:
                    pass
                total_time += time.perf_counter() - t0
            rows.append({"bits": bits, "m": m, "trials": trials,
                         "success": ok, "rate": ok / trials,
                         "avg_sec": total_time / trials})
    path = os.path.join(RESULTS, "lattice_success.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return rows


def reuse_experiment(ns=(10, 20, 50, 100), trials=50):
    """注入一对同 nonce 签名，测不同签名总数下的检测与恢复成功率。"""
    ensure_results()
    rows = []
    for n in ns:
        ok, t_detect, t_recover = 0, 0.0, 0.0
        for _ in range(trials):
            d, k = secrets.randbelow(N - 1) + 1, secrets.randbelow(N - 1) + 1
            sigs = []
            for i in range(n):
                z = msg_hash(f"msg-{i}".encode())
                r, s = sign(z, d, k if i in (0, 1) else secrets.randbelow(N - 1) + 1)
                sigs.append({"r": r, "s": s, "z": z})
            t0 = time.perf_counter()
            pairs = detect_reuse(sigs)
            t_detect += time.perf_counter() - t0
            if pairs:
                t1 = time.perf_counter()
                try:
                    d_rec, _ = recover_private_key(sigs[pairs[0][0]], sigs[pairs[0][1]])
                    if d_rec == d:
                        ok += 1
                except ValueError:
                    pass
                t_recover += time.perf_counter() - t1
        rows.append({"n": n, "trials": trials, "success": ok,
                     "rate": ok / trials,
                     "detect_ms": 1000 * t_detect / trials,
                     "recover_ms": 1000 * t_recover / trials})
    path = os.path.join(RESULTS, "reuse_benchmark.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return rows


def plot(rows):
    """生成成功率热力图。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    bits_list = sorted({r["bits"] for r in rows})
    m_list = sorted({r["m"] for r in rows})
    grid = [[0.0] * len(m_list) for _ in bits_list]
    for r in rows:
        grid[bits_list.index(r["bits"])][m_list.index(r["m"])] = r["rate"]

    fig, ax = plt.subplots(figsize=(8, 5))
    im = ax.imshow(grid, cmap="RdYlGn", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(m_list)), m_list)
    ax.set_yticks(range(len(bits_list)), bits_list)
    ax.set_xlabel("Number of signatures (m)")
    ax.set_ylabel("Leaked low bits (b)")
    ax.set_title("Lattice attack success rate")
    for i in range(len(bits_list)):
        for j in range(len(m_list)):
            ax.text(j, i, f"{grid[i][j]:.2f}", ha="center", va="center")
    fig.colorbar(im, ax=ax, label="Success rate")
    fig.tight_layout()
    path = os.path.join(RESULTS, "lattice_success.png")
    fig.savefig(path, dpi=150)
    return path
