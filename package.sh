#!/usr/bin/env bash
# Build a distributable tarball with a top-level directory
set -euo pipefail
cd "$(dirname "$0")"

NAME="ecdsa-nonce-lab"
OUT="${NAME}-ubuntu2204.tar.gz"
STAGE="/tmp/${NAME}-stage"

echo "=== Building $OUT ==="
rm -rf "$STAGE" && mkdir -p "$STAGE/$NAME"
cp -r app/ tests/ docs/ appendix/ demo/ results/ samples/ \
      config.yaml .env.example requirements.txt \
      Dockerfile docker-compose.yml \
      run.py start.py install.sh \
      README.md INSTALL.md CHANGELOG.md \
      .github/ "$STAGE/$NAME/" 2>/dev/null || true

tar -czf "$OUT" -C "$STAGE" "$NAME"
rm -rf "$STAGE"

echo "Created: $OUT"
echo "Size: $(du -h "$OUT" | cut -f1)"
echo "=== Contents (top level) ==="
tar -tzf "$OUT" | cut -d/ -f2 | sort -u
