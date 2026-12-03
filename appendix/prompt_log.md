# 脱敏 Prompt 与关键对话记录

说明：对应台账 3 条，截图存于本目录。禁止编造（M5）。

## 记录 1 — Hy4 flash / Harness
- 任务：仓库骨架与 CI 设计
- Prompt 摘要：设计 ECDSA 检测工具仓库结构，含一键部署、配置分离、REST API、测试、CI、文档，端口 [学号]。
- 回复摘要：目录树 + CI 步骤（lint/test/build）
- 处理：采纳，端口改 1745

## 记录 2 — DeepSeek-V4.1-Flash / 函数生成
- 任务：格攻击核心函数
- Prompt 摘要：nonce 部分泄露如何恢复私钥？t_i 符号是 +r*s^-1 还是 -r*s^-1？
- 回复摘要：t_i 应为 +r_i*s_i^-1
- 处理：修改后人工验证 MATCH

## 记录 3 — Kimi-K3 / 文档研读
- 任务：sympy/fpylll 方案对比
- Prompt 摘要：对比两者在 256 位大整数 HNP 攻击中的适用性
- 回复摘要：sympy 精度不足，fpylll 更稳
- 处理：采纳，写入选型对比
