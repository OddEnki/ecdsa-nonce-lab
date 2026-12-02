"""直接启动服务：不依赖 run.py 的 __main__ 分支。"""
from run import create_app

app = create_app()
print("Starting ECDSA Nonce Lab at http://localhost:1745", flush=True)
app.run(host="0.0.0.0", port=1745, debug=False, use_reloader=False)
