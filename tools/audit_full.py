from pathlib import Path
import tarfile

pkg = Path("ecdsa-nonce-lab-ubuntu2204.tar.gz")
assert pkg.exists(), "包不存在"
P = "ecdsa-nonce-lab/"

with tarfile.open(pkg) as t:
    names = t.getnames()
    inst = t.extractfile(P + "install.sh").read().decode("utf-8")
    req = t.extractfile(P + "requirements.txt").read().decode("utf-8")
    cfg = t.extractfile(P + "config.yaml").read().decode("utf-8")

results = []
def chk(cond, label):
    results.append((bool(cond), label))

for token, label in [
    ("Configure apt mirror", "自动换 apt 源"),
    ("Ensure sudo present", "自动装 sudo"),
    ("id -u", "root/普通用户判断"),
    ("apt-get install -y python3.10", "装 Python 3.10"),
    ("python3.10 -m venv", "建虚拟环境"),
    ("pip install", "装 Python 依赖(pip install)"),
    ("-r requirements.txt", "装 Python 依赖(requirements)"),
    ("Verify installation", "安装后自检"),
    ("start.py", "提示启动方式"),
]:
    chk(token in inst, "install.sh: " + label)

for p in ["flask", "fpylll", "cysignals", "numpy", "scipy", "sympy",
          "pytest", "pytest-cov", "pyyaml", "requests", "matplotlib"]:
    chk(p.lower() in req.lower(), "requirements 含 " + p)

chk("1745" in cfg, "config.yaml 端口 1745")

for f in ["app/core/curve.py", "app/core/ecdsa.py", "app/core/nonce_reuse.py",
          "app/core/lattice.py", "app/core/stats.py", "app/api/server.py",
          "app/web/templates/index.html", "tests/test_lattice_strict.py",
          "Dockerfile", "docker-compose.yml", "docs/README.md",
          "docs/USER_MANUAL.md", "docs/DESIGN.md", "INSTALL.md"]:
    chk(P + f in names, "包内含 " + f)

passed = sum(1 for c,_ in results if c)
failed = [l for c,l in results if not c]
print("PASS:", passed, "/", len(results))
for l in failed:
    print("  FAIL:", l)
print("OVERALL:", "ALL PASS" if not failed else str(len(failed)) + " FAILED")
