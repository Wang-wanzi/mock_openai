import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask
from src.config import SERVER_HOST, SERVER_PORT, SERVER_DEBUG
from src.routes import api_bp

# 创建Flask应用实例
app = Flask(__name__)

# 注册API路由蓝图
app.register_blueprint(api_bp)

# 启动服务
if __name__ == '__main__':
    app.run(
        host=SERVER_HOST,
        port=SERVER_PORT,
        debug=SERVER_DEBUG
    )