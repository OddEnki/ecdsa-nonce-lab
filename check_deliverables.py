from pathlib import Path

groups = {
    "P1 deploy": ["docker-compose.yml", "Dockerfile", "install.sh"],
    "P2 config": ["config.yaml", ".env.example"],
    "P3 api": ["app/api/server.py", "docs/USER_MANUAL.md"],
    "P4 web": ["app/web/templates/index.html", "app/web/static/style.css"],
    "P5 tests": ["tests/test_lattice_strict.py", "tests/test_api.py", "tests/test_stats.py"],
    "P6 ci": [".github/workflows/ci.yml", "CHANGELOG.md"],
    "P7 docs": ["docs/README.md", "docs/USER_MANUAL.md", "docs/DESIGN.md"],
    "M2-M4": ["docs/MODEL_SELECTION.md", "docs/MODEL_USAGE_LEDGER.md", "docs/CORRECTION_REPORT.md"],
    "video": ["demo/VIDEO_SCRIPT.md"],
    "core": ["app/core/curve.py", "app/core/ecdsa.py", "app/core/nonce_reuse.py", "app/core/lattice.py", "app/core/stats.py"],
    "results": ["results/lattice_success.csv", "results/reuse_benchmark.csv", "results/lattice_success.png"],
}

all_ok = True
for cat, files in groups.items():
    missing = [f for f in files if not Path(f).exists()]
    status = "OK" if not missing else "MISSING: " + ", ".join(missing)
    print(cat + ": " + status)
    if missing:
        all_ok = False

print()
print("OVERALL:", "ALL PRESENT" if all_ok else "SOME MISSING")

readme = Path("docs/README.md").read_text(encoding="utf-8") if Path("docs/README.md").exists() else ""
for token in ["3.10.12", "1745", "94%"]:
    print("README has " + token + ":", token in readme)
