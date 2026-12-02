# ECDSA Nonce 安全检测工具

签名安全检测工具：nonce 重用分析 + 私钥恢复验证 + 格攻击 + 报告导出。

## 环境
- Windows 10 → WSL2 → Ubuntu 22.04.5 LTS
- Python 3.10.12（明确版本号）
- B/S 架构，端口 1745（学号后四位）

## 一键部署
    docker compose up --build
浏览器打开 http://localhost:1745

Ubuntu 原生一键安装：
    bash install.sh
    python start.py

## 功能
- nonce 重用检测（按 r 分组，O(N)）
- 两条同 nonce 签名恢复私钥
- 格攻击：nonce 低位泄露时通过 HNP + LLL 恢复私钥
- 量化实验：样本数 × 泄露位数 × 成功率
- REST API + Web 界面 + 报告导出

## 测试
    python -m pytest tests/ --cov=app --cov-fail-under=60
27 个测试，覆盖率 94%。

## 技术要点
- 曲线：secp256k1，纯 Python 实现（已用 SEC2 标准向量校验）
- 格规约：fpylll（sympy 在大整数下失效）
- 理论边界：b < 256(m-1)/(m+1)，实测相变与理论吻合

## 局限
- 格攻击依赖泄露比特位置固定、样本同私钥
- 开发服务器不适合生产部署
