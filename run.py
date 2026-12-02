"""启动入口（放在项目根目录）：端口从 config.yaml 读取。"""
import os

import yaml
from flask import Flask, render_template

from app.api.server import app as api_bp

CONFIG = os.environ.get("APP_CONFIG", "config.yaml")


def create_app():
    with open(CONFIG) as f:
        cfg = yaml.safe_load(f)
    flask_app = Flask(
        __name__,
        template_folder="app/web/templates",
        static_folder="app/web/static",
    )

    @flask_app.get("/")
    def index():
        return render_template("index.html")

    flask_app.register_blueprint(api_bp)
    flask_app.config["PORT"] = int(cfg["port"])
    return flask_app


if __name__ == "__main__":
    application = create_app()
    application.run(host="0.0.0.0", port=application.config["PORT"], debug=False)
