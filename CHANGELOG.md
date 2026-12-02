# Changelog

## [1.0.0] - 2026-12-01

### Added
- ECDSA sign/verify on secp256k1 (pure Python)
- Nonce reuse detection and private key recovery
- Lattice attack (HNP + fpylll) for partial nonce leakage
- Quantitative experiments: sample count vs success rate
- REST API (health / detect / recover / lattice)
- Web UI with sample input, result board and report export
- Dockerfile and docker-compose for one-click deployment
- Unit tests with high coverage

### Changed
- Switched LLL backend from sympy (failed on large integers) to fpylll

[1.0.0]: https://github.com/your-repo/ecdsa-nonce-lab/releases/tag/v1.0.0
