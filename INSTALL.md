# 一键安装说明文档

ECDSA Nonce 安全检测工具在 Ubuntu 22.04 下的安装与启动说明。

## 方式 A：一键脚本安装（推荐）

1. 解压部署包：
       tar -xzf ecdsa-nonce-lab-ubuntu2204.tar.gz
       cd ecdsa-nonce-lab

2. 运行一键安装：
       bash install.sh

   脚本自动完成：安装系统依赖（Python 3.10 / venv / GMP 库）→ 创建虚拟环境 → 安装 Python 依赖 → 自检（签名验签）→ 提示启动。

3. 启动服务：
       source .venv/bin/activate
       python start.py

4. 浏览器打开 http://localhost:1745

环境自检（不安装，仅检查）可用：bash install.sh --check

## 方式 B：Docker 一键部署

1. 确保已安装 docker 与 docker compose
2. 在项目根目录运行：
       docker compose up --build
3. 浏览器打开 http://localhost:1745

## 验证安装成功

    curl -s http://localhost:1745/api/health

应返回 {"service":"ecdsa-nonce-lab","status":"ok"}

运行测试：

    python -m pytest tests/ --cov=app --cov-fail-under=60

预期 27 个测试通过，覆盖率 94%。

## 系统要求

- Ubuntu 22.04 LTS（x86_64）
- 网络连接（pip 使用清华源加速）
- 约 2GB 可用磁盘空间

## 常见问题

- 若 apt 报权限错误，确认当前用户有 sudo 权限
- 若 pip 下载慢，脚本已配置清华源；也可手动设置 PIP_INDEX_URL
- 若端口 1745 被占用：ss -ltnp | grep 1745 后关闭占用进程
- fpylll 需要 GMP 库，脚本已自动安装 libgmp-dev
