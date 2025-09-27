import pytest
from flask_testing import TestCase
from flask import Flask
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# 导入Flask应用实例
from app import app as flask_app
from src.config import AVAILABLE_MODELS

class BaseTestCase(TestCase):
    """基础测试类，用于设置测试环境"""
    
    def create_app(self):
        """创建Flask应用实例用于测试"""
        flask_app.config['TESTING'] = True
        flask_app.config['WTF_CSRF_ENABLED'] = False
        return flask_app
    
    def setUp(self):
        """测试前的设置"""
        pass
    
    def tearDown(self):
        """测试后的清理"""
        pass

@pytest.fixture
def client():
    """提供测试客户端的fixture"""
    flask_app.config['TESTING'] = True
    
    with flask_app.test_client() as client:
        yield client

@pytest.fixture
def valid_completion_request():
    """提供有效的completion请求数据"""
    return {
        "model": AVAILABLE_MODELS[0],
        "prompt": "Hello!",
        "max_tokens": 50
    }

@pytest.fixture
def streaming_completion_request():
    """提供流式completion请求数据"""
    return {
        "model": AVAILABLE_MODELS[0],
        "prompt": "Hello!",
        "max_tokens": 50,
        "stream": True
    }