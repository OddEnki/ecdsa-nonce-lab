# 设计说明书

## 架构
B/S 模式：浏览器 → Flask(端口1745) → core 算法层 → results 输出。
模块：curve（曲线）、ecdsa（签名）、nonce_reuse（重用攻击）、lattice（格攻击）、stats（量化）。

## 核心算法
### nonce 重用
s_i*k = z_i + r_i*d (mod n)。两式相减消去 d：
k = (z1-z2)/(s1-s2) mod n，d = (s1*k - z1)/r mod n。
实现枚举 ±s1, ±s2 四种符号，兼容低-s 规范化。

### 格攻击（HNP）
假设 nonce 低 b 位未知：k_i = a_i + x_i, 0<=x_i<2^b。
推导：x_i = (r_i*s_i^-1)*d + (z_i*s_i^-1 - a_i) (mod n)。
构造 (m+2) 维格，LLL 规约后从短向量读 d。
理论可行边界：b < 256*(m-1)/(m+1)。

## 技术取舍
- 曲线选 secp256k1：参数简单、资料丰富；用 SEC2 标准向量校验点运算。
- LLL 实现：sympy 在 512 位整数下 AssertionError（mu_small），改用 fpylll（C/GMP），更快更稳。
- 配置分离：config.yaml + .env.example，仓库无密钥。
- Web 前端用原生 JS，无构建步骤，便于一键部署。

## 量化结果
- nonce 重用：n=10~100，成功率 100%；检测 <0.03ms，恢复约 3.8ms。
- 格攻击：b<=128 各样本数均 100%；b=170,m=5 为 80%；b=200,m=5/8 为 0%，m>=10 恢复 100%。与理论吻合。
- 基准：格攻击 0.0004~0.011s（fpylll）。

## 加固要求
1. nonce 必须用 CSPRNG（secrets.randbelow），禁用 random。
2. 推荐 RFC 6979 确定性 nonce。
3. 签发前对 r 短期去重告警。
4. 私钥存 HSM/KMS 或环境变量，不入库入仓。
