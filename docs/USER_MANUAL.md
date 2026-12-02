# 用户手册

## 启动
1. docker compose up --build  或  python start.py
2. 浏览器访问 http://localhost:1745

## 界面操作
1. 文本框粘贴签名样本 JSON 数组，每项：
   {"r": "0x...", "s": "0x...", "msg_hex": "消息十六进制"}
   格攻击样本额外需要 k_high 字段（nonce 高位）。
2. 点击按钮：
   - 检测 nonce 重用：返回 reuse_pairs 和 count
   - 从重用恢复私钥：取前两条签名恢复私钥和 nonce
   - 格攻击恢复：按给定泄露位数执行 HNP 攻击
3. 点击"导出报告"下载 Markdown 结果。

## REST API
端点            方法  请求体                        成功              错误码
/api/health     GET   -                             200               -
/api/detect     POST  签名数组                      200 + reuse_pairs 400 格式错误
/api/recover    POST  签名数组(>=2)                 200 + private_key 422 样本不足/无重用
/api/lattice    POST  {signatures, leak_bits}       200 + private_key 400/422
/api/stats      POST  {bits_list,m_list,trials}     200 + 量化结果表   400 参数错误

## 生成演示样本
两条使用同一 k 的签名即可触发重用攻击：
    from app.core.curve import N
    from app.core.ecdsa import msg_hash, sign
    z1, z2 = msg_hash(b'm1'), msg_hash(b'm2')
    r1, s1 = sign(z1, d, k)
    r2, s2 = sign(z2, d, k)
