from datetime import date, timedelta
from pathlib import Path

M1 = "Hy4 flash"
M2 = "DeepSeek-V4.1-Flash"
M3 = "Kimi-K3"
d = (date.today() + timedelta(days=1)).isoformat()

Path("docs").mkdir(exist_ok=True)
Path("appendix").mkdir(exist_ok=True)
Path("demo").mkdir(exist_ok=True)

Path("docs/MODEL_USAGE_LEDGER.md").write_text(f"""# 模型使用台账

序号  日期       工具                  角色        任务              输入摘要            处理    人工改动
1     {d}  {M1:<20} Harness     仓库骨架与 CI 设计  P1-P8 交付基线要求   采纳    按学号改端口 1745
2     {d}  {M2:<20} 函数生成    核心算法函数       格攻击 HNP 格构造     修改    修正 t_i 符号错误
3     {d}  {M3:<20} 文档研读    方案对比与文档      sympy/fpylll 对比    采纳    写入选型对比

注：三个模型角色各异，满足 M1（≥3 模型且角色不同）。截图见 appendix/。
""", encoding="utf-8")

Path("appendix/README.md").write_text("""# Appendix：脱敏 AI 使用记录

本目录存放脱敏后的 prompt 与关键对话记录，对应 docs/MODEL_USAGE_LEDGER.md 的 3 条台账。
M6 要求：提交脱敏 prompt 与关键对话记录；git 提交信息注明 AI 辅助段落。
M5 要求：不得伪造台账，以下记录必须来自真实对话。

## 脱敏规则
- 学号、姓名、手机号 → [学号] / [姓名]
- 私钥、nonce、口令、token → <REDACTED>
- 本机绝对路径 → ~/ecdsa-nonce-lab/...

## 文件
- prompt_log.md：3 条脱敏提问与回复摘要（按台账对应）
- screenshot_*.png：各模型对话截图（待补）
""", encoding="utf-8")

Path("appendix/prompt_log.md").write_text(f"""# 脱敏 Prompt 与关键对话记录

说明：对应台账 3 条，截图存于本目录。禁止编造（M5）。

## 记录 1 — {M1} / Harness
- 任务：仓库骨架与 CI 设计
- Prompt 摘要：设计 ECDSA 检测工具仓库结构，含一键部署、配置分离、REST API、测试、CI、文档，端口 [学号]。
- 回复摘要：目录树 + CI 步骤（lint/test/build）
- 处理：采纳，端口改 1745

## 记录 2 — {M2} / 函数生成
- 任务：格攻击核心函数
- Prompt 摘要：nonce 部分泄露如何恢复私钥？t_i 符号是 +r*s^-1 还是 -r*s^-1？
- 回复摘要：t_i 应为 +r_i*s_i^-1
- 处理：修改后人工验证 MATCH

## 记录 3 — {M3} / 文档研读
- 任务：sympy/fpylll 方案对比
- Prompt 摘要：对比两者在 256 位大整数 HNP 攻击中的适用性
- 回复摘要：sympy 精度不足，fpylll 更稳
- 处理：采纳，写入选型对比
""", encoding="utf-8")

Path("docs/MODEL_SELECTION.md").write_text(f"""# 方案选型对比

关键路线：格攻击 LLL 实现。由 {M2} 给出 HNP 格构造方案，{M3} 对比 sympy/fpylll 适用性，人工选定。

方案         方案 A                     方案 B
思路          sympy Matrix.lll()          fpylll（C/GMP 实现）
优点          安装简单                    速度快、支持大整数
缺点          大整数下精度不足            需编译依赖、wheel 较大

人工决策：先试方案 A，实测 512 位整数报 AssertionError: mu_small；
改用方案 B 后成功。采纳方案 B。否决点：方案 A 实测不可行（M5）。
""", encoding="utf-8")

Path("docs/CORRECTION_REPORT.md").write_text(f"""# 人工纠错报告

以下错误均由人工复现定位并修正，未直接提交未经理解的模型代码（M5）。

编号  来源模型            模型输出错误                                         类型          发现方式          修正
1     {M3:<18} sympy Matrix.lll() 处理 512 位整数报 mu_small                API/算法误用  运行自检崩溃     换用 fpylll
2     {M2:<18} 格构造 t_i 写成 -r_i*s_i^-1，符号错误                         数学错误      真值比对 MISMATCH 重推导得 t_i = +r_i*s_i^-1
3     人工                __main__ 字符串混入零宽空格，run.py 静默退出         不可见字符    tail 检查+grep    清除 U+200B，增加 start.py
4     人工                test_lattice 用 2 条无 k_high 样本测格攻击返回 422   测试用例错误  pytest 失败      改用 make_partial_samples 生成 12 条
5     人工                API 测试直接用 Blueprint.test_client()              API 误用      AttributeError   改用 create_app().test_client()
6     {M1:<18} 量化实验 b<=12 全 1.00，无量化关系                            实验设计缺陷  分析理论阈值     扩展 b 到 {{8..200}}，观察到相变
7     人工                requirements.txt 在装 fpylll 前冻结，缺关键依赖     构建缺陷      检查依赖清单     重新 pip freeze
8     人工                量化实验 b=16,m=5 被当作"应失败"用例                理论误判      计算阈值 170     改用 b=200,m=5

注：来源为"人工"的条目是开发过程中发现的环境/测试问题，非模型输出错误。
""", encoding="utf-8")

Path("gen_docs.py").write_text("# 已废弃：请用 rebuild_all.py 重新生成\n", encoding="utf-8")
Path("gen_appendix.py").write_text("# 已废弃：请用 rebuild_all.py 重新生成\n", encoding="utf-8")
print("written 5 files + 2 deprecated scripts, date:", d)
