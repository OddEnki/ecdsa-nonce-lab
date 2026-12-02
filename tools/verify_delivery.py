from pathlib import Path
import tarfile
import re

pkg = Path("ecdsa-nonce-lab-ubuntu2204.tar.gz")
assert pkg.exists(), "部署包不存在"

with tarfile.open(pkg) as t:
    names = t.getnames()

need = [
    "ecdsa-nonce-lab/Dockerfile",
    "ecdsa-nonce-lab/docker-compose.yml",
    "ecdsa-nonce-lab/README.md",
    "ecdsa-nonce-lab/INSTALL.md",
    "ecdsa-nonce-lab/docs/README.md",
    "ecdsa-nonce-lab/docs/USER_MANUAL.md",
    "ecdsa-nonce-lab/docs/DESIGN.md",
    "ecdsa-nonce-lab/install.sh",
    "ecdsa-nonce-lab/app/api/server.py",
    "ecdsa-nonce-lab/app/web/templates/index.html",
    "ecdsa-nonce-lab/app/core/lattice.py",
    "ecdsa-nonce-lab/tests/test_lattice_strict.py",
    "ecdsa-nonce-lab/results/lattice_success.csv",
]
missing = [n for n in need if n not in names]
print("包内关键文件:", "全部齐全" if not missing else "缺 " + str(missing))

with tarfile.open(pkg) as t:
    ledger = t.extractfile("ecdsa-nonce-lab/docs/MODEL_USAGE_LEDGER.md").read().decode("utf-8")
rows = [l for l in ledger.splitlines() if re.match(r"^\d+\s", l)]
print("台账条数:", len(rows), "(应为 3)")
for m in ["Hy4 flash", "DeepSeek-V4.1-Flash", "Kimi-K3"]:
    print("  含", m, ":", m in ledger)
stale = [s for s in ["Codex", "千问", "20:10"] if s in ledger]
print("  旧内容残留:", stale if stale else "无")
print("OVERALL:", "ALL PASS" if not missing and len(rows)==3 and not stale else "FAILED")
