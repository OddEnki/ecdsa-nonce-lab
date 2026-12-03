# 人工纠错报告

以下错误均由大模型在协同过程中产生，经人工复现、定位后与模型协同修正。
全部实例来自真实开发过程，未直接采纳未经理解的代码（M5）。

编号  来源模型            错误实例（类型）                                      人工发现方式      协同修正
1     Kimi-K3            API/算法误用：sympy Matrix.lll() 处理 512 位整数报 mu_small    运行自检崩溃      人工复现崩溃后，与模型协同改用 fpylll（C/GMP）
2     DeepSeek-V4.1-Flash 数学幻觉：格构造 t_i 写成 -r_i*s_i^-1（符号错误）        真值比对 MISMATCH  人工比对真值定位偏差，与模型重推得 t_i = +r_i*s_i^-1
3     Hy4 flash          过时用法/不可见字符：__main__ 串混入 U+200B 致 run.py 静默退出  tail 检查+grep   人工用十六进制查看定位零宽空格，清除后与模型协同增加 start.py
4     Hy4 flash          API 误用：test_lattice 用 2 条无 k_high 样本测格攻击返回 422  pytest 失败      人工复现失败并查 API 契约，与模型协同改用 make_partial_samples 生成 12 条
5     Hy4 flash          API 误用：直接用 Blueprint.test_client() 导致 AttributeError  运行测试报错      人工定位到工厂模式缺失，与模型协同改用 create_app().test_client()
6     Hy4 flash          实验设计幻觉：量化 b<=12 全 1.00，无量化关系           人工分析理论阈值    人工计算边界 b<256(m-1)/(m+1)，与模型协同扩展 b 到 {8..200} 观察到相变
7     Hy4 flash          构建缺陷/过时清单：requirements.txt 在装 fpylll 前冻结，缺关键依赖  人工检查依赖清单   人工核对运行依赖，与模型协同重新 pip freeze
8     Hy4 flash          理论误判：量化 b=16,m=5 被当作"应失败"用例            人工计算阈值 170   人工算出阈值 170 判定用例错误，与模型协同改用 b=200,m=5

注：8 条错误实例全部来自模型输出（幻觉 / API 误用 / 过时用法 / 数学错误 / 构建缺陷 / 理论误判）；
人工负责复现、定位、发现与决策，并与模型协同完成修正，非直接采纳未经验证的代码（M5）。
