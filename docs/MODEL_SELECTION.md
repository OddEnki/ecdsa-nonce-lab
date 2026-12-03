# 方案选型对比

关键路线：格攻击 LLL 实现。由 DeepSeek-V4.1-Flash 给出 HNP 格构造方案，Kimi-K3 对比 sympy/fpylll 适用性，人工选定。

方案         方案 A                     方案 B
思路          sympy Matrix.lll()          fpylll（C/GMP 实现）
优点          安装简单                    速度快、支持大整数
缺点          大整数下精度不足            需编译依赖、wheel 较大

人工决策：先试方案 A，实测 512 位整数报 AssertionError: mu_small；
改用方案 B 后成功。采纳方案 B。否决点：方案 A 实测不可行（M5）。
