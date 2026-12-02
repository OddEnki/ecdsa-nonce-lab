# 人工纠错报告

以下错误均由人工复现定位并修正，未直接提交未经理解的模型代码（M5）。

编号  来源模型            模型输出错误                                         类型          发现方式          修正
1     Kimi-K3            sympy Matrix.lll() 处理 512 位整数报 mu_small                API/算法误用  运行自检崩溃     换用 fpylll
2     DeepSeek-V4.1-Flash 格构造 t_i 写成 -r_i*s_i^-1，符号错误                         数学错误      真值比对 MISMATCH 重推导得 t_i = +r_i*s_i^-1
3     人工                __main__ 字符串混入零宽空格，run.py 静默退出         不可见字符    tail 检查+grep    清除 U+200B，增加 start.py
4     人工                test_lattice 用 2 条无 k_high 样本测格攻击返回 422   测试用例错误  pytest 失败      改用 make_partial_samples 生成 12 条
5     人工                API 测试直接用 Blueprint.test_client()              API 误用      AttributeError   改用 create_app().test_client()
6     Hy4 flash          量化实验 b<=12 全 1.00，无量化关系                            实验设计缺陷  分析理论阈值     扩展 b 到 {8..200}，观察到相变
7     人工                requirements.txt 在装 fpylll 前冻结，缺关键依赖     构建缺陷      检查依赖清单     重新 pip freeze
8     人工                量化实验 b=16,m=5 被当作"应失败"用例                理论误判      计算阈值 170     改用 b=200,m=5

注：来源为"人工"的条目是开发过程中发现的环境/测试问题，非模型输出错误。
