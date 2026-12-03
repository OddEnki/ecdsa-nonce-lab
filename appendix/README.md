# Appendix：脱敏 AI 使用记录

本目录存放脱敏后的 prompt 与关键对话记录，对应 docs/MODEL_USAGE_LEDGER.md 的 3 条台账。
M6 要求：提交脱敏 prompt 与关键对话记录；git 提交信息注明 AI 辅助段落。
M5 要求：不得伪造台账，以下记录必须来自真实对话。

## 脱敏规则
- 学号、姓名、手机号 → [学号] / [姓名]
- 私钥、nonce、口令、token → <REDACTED>
- 本机绝对路径 → ~/ecdsa-nonce-lab/...

## 文件
- prompt_log.md：3 条脱敏提问与回复摘要（按台账对应）
- screenshot_1.png：Hy4 flash / Harness 仓库骨架与 CI
- screenshot_2.png：DeepSeek-V4.1-Flash / 函数生成 格攻击推导
- screenshot_3.png：Kimi-K3 / 文档研读 sympy/fpylll 对比
