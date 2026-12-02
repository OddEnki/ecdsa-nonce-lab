"""生成 Web 界面演示样本：2 条同 nonce 签名 + 100 条格攻击样本。"""
import json
import secrets

from app.core.curve import N
from app.core.ecdsa import sign

d = secrets.randbelow(N - 1) + 1
k = secrets.randbelow(N - 1) + 1

reuse = []
for _ in range(2):
    z = secrets.randbelow(N - 1) + 1
    r, s = sign(z, d, k)
    reuse.append({"r": hex(r), "s": hex(s), "z": hex(z)})

leak = 12
lattice = []
for _ in range(100):
    kk = secrets.randbelow(N - 1) + 1
    z = secrets.randbelow(N - 1) + 1
    r, s = sign(z, d, kk)
    lattice.append({"r": hex(r), "s": hex(s), "z": hex(z), "k_high": hex(kk >> leak)})

with open("samples/reuse_demo.json", "w") as f:
    json.dump(reuse, f, indent=2)
with open("samples/lattice_demo.json", "w") as f:
    json.dump(lattice, f, indent=2)
print("real private key d =", hex(d))
print("samples/reuse_demo.json: 2 signatures, same nonce")
print("samples/lattice_demo.json: 100 signatures, leak_bits =", leak)
