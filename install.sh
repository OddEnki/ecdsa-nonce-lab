#!/usr/bin/env bash
# ECDSA Nonce Lab - Ubuntu 22.04 one-click installer
set -euo pipefail
cd "$(dirname "$0")"

echo "=== [1/7] Check environment ==="
if [ -f /etc/os-release ]; then
    . /etc/os-release
    echo "OS: $PRETTY_NAME"
fi

if [ "${1:-}" = "--check" ]; then
    echo "--check mode"
    python3.10 --version 2>/dev/null || echo "WARN: python3.10 not found"
    echo "files: app=$(test -d app && echo OK || echo MISSING) requirements=$(test -f requirements.txt && echo OK || echo MISSING)"
    exit 0
fi

# root 用户不需要 sudo；普通用户用 sudo
if [ "$(id -u)" -eq 0 ]; then
    SUDO=""
    echo "Running as root, skip sudo"
else
    SUDO="sudo"
    echo "Running as normal user, will use sudo"
fi

echo "=== [2/7] Configure apt mirror ==="
if [ -f /etc/apt/sources.list ]; then
    $SUDO sed -i 's|http://archive.ubuntu.com/ubuntu|https://mirrors.aliyun.com/ubuntu|g; s|http://security.ubuntu.com/ubuntu|https://mirrors.aliyun.com/ubuntu|g' /etc/apt/sources.list 2>/dev/null || true
fi

echo "=== [3/7] Ensure sudo present ==="
if ! command -v sudo >/dev/null 2>&1; then
    apt-get update
    apt-get install -y sudo
fi

echo "=== [4/7] Install system packages ==="
$SUDO apt-get update
$SUDO apt-get install -y python3.10 python3.10-venv python3-pip libgmp-dev libmpfr-dev libmpc-dev gcc

echo "=== [5/7] Create venv ==="
python3.10 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate

echo "=== [6/7] Install Python deps ==="
python -m pip install --upgrade pip
python -m pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

echo "=== [7/7] Verify installation ==="
python - <<'PYEOF'
from app.core.curve import N
from app.core.ecdsa import msg_hash, sign, verify, public_key
z = msg_hash(b"selftest")
d, k = 12345, 6789
r, s = sign(z, d, k)
assert verify(z, (r, s), public_key(d))
print("core modules OK, curve bits:", N.bit_length())
PYEOF

echo "=== Done ==="
echo "Start with: source .venv/bin/activate && python start.py"
echo "Then open http://localhost:1745"
