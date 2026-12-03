# 模型使用台账

序号  日期       工具                  角色        任务              输入摘要            处理    人工改动                对应提交
1     2026-12-02  Hy4 flash            Harness     仓库骨架与 CI 设计  P1-P8 交付基线要求   采纳    按学号改端口 1745      af5f2d3
2     2026-12-02  DeepSeek-V4.1-Flash  函数生成    核心算法函数       格攻击 HNP 格构造     修改    修正 t_i 符号错误      af5f2d3
3     2026-12-02  Kimi-K3              文档研读    方案对比与文档      sympy/fpylll 对比    采纳    写入选型对比          af5f2d3

注：三个模型角色各异，满足 M1（≥3 模型且角色不同）。截图见 appendix/。
注：纠错实例均为模型输出错误，由人工复现发现并与模型协同修正，详见 docs/CORRECTION_REPORT.md（8 条）。

## 与仓库提交记录的对应说明（M3 / M6 / 闸门4）

本台账与 git 提交记录相互印证，每条记录均可通过 git show <提交号> 核对：

- 第 1 条 Hy4 flash（仓库骨架与 CI）：对应提交 af5f2d3（feat: ECDSA nonce lab v1.0，AI-assisted, human-verified），证据文件 .github/workflows/ci.yml、Dockerfile、run.py、config.yaml。
- 第 2 条 DeepSeek-V4.1-Flash（格攻击函数）：同在 af5f2d3 中，app/core/lattice.py 为该模型生成的 HNP 格构造初稿；人工复核时发现 t_i 符号错误（见纠错报告第 2 条），修正后入库，故处理列为"修改"。
- 第 3 条 Kimi-K3（方案对比）：同在 af5f2d3 中，docs/MODEL_SELECTION.md 记录了该模型对 sympy/fpylll 的对比结论；人工实测后采纳 fpylll 方案。

三条记录集中于首次提交 af5f2d3，因为项目骨架、核心算法与选型文档均在首次交付时一并完成，符合实际开发过程。
后续提交 53c6a86 / 791f911 / 31e5eb5 / a4616b7 均带 (AI-assisted) 标注，记录迭代过程中的人工修正与证据补充，与纠错报告 8 条实例相互对应。

核对命令（教师可现场执行）：

    git log --oneline
    git show af5f2d3 --stat
    git show af5f2d3 -- app/core/lattice.py
