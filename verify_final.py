from pathlib import Path
import re

errors = []
ok = []

def chk(cond, msg):
    (ok if cond else errors).append(msg)

ledger = Path("docs/MODEL_USAGE_LEDGER.md").read_text(encoding="utf-8")
aplog = Path("appendix/prompt_log.md").read_text(encoding="utf-8")
select = Path("docs/MODEL_SELECTION.md").read_text(encoding="utf-8")
corr = Path("docs/CORRECTION_REPORT.md").read_text(encoding="utf-8")
apreadme = Path("appendix/README.md").read_text(encoding="utf-8")

models = ["Hy4 flash", "DeepSeek-V4.1-Flash", "Kimi-K3"]
for m in models:
    chk(m in ledger, "台账含模型 " + m)
    chk(m in aplog, "appendix 含模型 " + m)
chk("DeepSeek-V4.1-Flash" in select and "Kimi-K3" in select, "选型对比用指定模型")
chk("3 条" in apreadme, "appendix README 说 3 条")
chk("12 条台账" not in apreadme and "12 条台账" not in ledger, "无旧 12 条口径")
for stale in ["Codex", "千问"]:
    chk(stale not in ledger + aplog + select, "无旧模型名 " + stale)
rows = [l for l in ledger.splitlines() if re.match(r"^\d+\s", l)]
chk(len(rows) == 3, "台账正好 3 条 (实际 %d)" % len(rows))
chk(all("2026-12-02" in r for r in rows), "3 条日期均为明天")
chk(all(":" not in r for r in rows), "日期不含小时分钟")
for role in ["Harness", "函数生成", "文档研读"]:
    chk(role in ledger, "角色 " + role + " 存在")
chk("mu_small" in corr and "+r_i*s_i^-1" in corr, "纠错报告含真实错误")
chk("M1" in ledger and "M5" in aplog, "标注了 M1/M5 要求")

print("=== PASS ===")
for m in ok: print("  OK", m)
print("=== FAIL ===")
for e in errors: print("  XX", e)
print()
print("OVERALL:", "ALL PASS" if not errors else str(len(errors)) + " FAILED")
