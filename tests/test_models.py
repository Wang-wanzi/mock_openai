import json
from tests.conftest import BaseTestCase
from src.config import AVAILABLE_MODELS

class TestModels(BaseTestCase):
    """测试models端点的功能"""
    
    def test_list_models_endpoint_exists(self):
        """测试list_models端点是否存在"""
        response = self.client.get('/v1/models')
        self.assertEqual(response.status_code, 200)
    
    def test_list_models_structure(self):
        """测试list_models响应的结构"""
        response = self.client.get('/v1/models')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        # 验证响应结构
        self.assertIn("object", data)
        self.assertEqual(data["object"], "list")
        self.assertIn("data", data)
        self.assertIsInstance(data["data"], list)
        
        # 验证数据长度是否与可用模型数量一致
        self.assertEqual(len(data["data"]), len(AVAILABLE_MODELS))
        
        # 验证每个模型的信息
        for model_info in data["data"]:
            self.assertIn("id", model_info)
            self.assertIn(model_info["id"], AVAILABLE_MODELS)  # 确保返回的模型ID在可用模型列表中
            self.assertIn("object", model_info)
            self.assertEqual(model_info["object"], "model")
            self.assertIn("created", model_info)
            self.assertIn("owned_by", model_info)
            self.assertEqual(model_info["owned_by"], "openai")
    
    def test_retrieve_model_exists(self):
        """测试retrieve_model端点是否存在"""
        for model_id in AVAILABLE_MODELS:
            response = self.client.get(f'/v1/models/{model_id}')
            self.assertEqual(response.status_code, 200)
    
    def test_retrieve_model_structure(self):
        """测试retrieve_model响应的结构"""
        for model_id in AVAILABLE_MODELS:
            response = self.client.get(f'/v1/models/{model_id}')
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.data)
            
            # 验证响应结构
            self.assertIn("id", data)
            self.assertEqual(data["id"], model_id)
            self.assertIn("object", data)
            self.assertEqual(data["object"], "model")
            self.assertIn("created", data)
            self.assertIn("owned_by", data)
            self.assertEqual(data["owned_by"], "openai")
    
    def test_retrieve_invalid_model(self):
        """测试获取不存在的模型的情况"""
        invalid_model_id = "invalid-model"
        response = self.client.get(f'/v1/models/{invalid_model_id}')
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        
        # 验证错误响应结构
        self.assertIn("error", data)
        self.assertIn("message", data["error"])
        self.assertEqual(data["error"]["message"], f"The model {invalid_model_id} does not exist.")
        self.assertIn("type", data["error"])
        self.assertEqual(data["error"]["type"], "invalid_request_error")
        self.assertIn("param", data["error"])
        self.assertEqual(data["error"]["param"], "model")
        self.assertIn("code", data["error"])
        self.assertEqual(data["error"]["code"], "model_not_found")
    
    def test_model_consistency(self):
        """测试list_models和retrieve_model返回的模型信息是否一致"""
        # 获取模型列表
        list_response = self.client.get('/v1/models')
        list_data = json.loads(list_response.data)
        
        # 逐个验证模型信息
        for model_info in list_data["data"]:
            model_id = model_info["id"]
            
            # 获取单个模型信息
            retrieve_response = self.client.get(f'/v1/models/{model_id}')
            retrieve_data = json.loads(retrieve_response.data)
            
            # 验证信息一致性
            self.assertEqual(model_info["id"], retrieve_data["id"])
            self.assertEqual(model_info["object"], retrieve_data["object"])
            self.assertEqual(model_info["created"], retrieve_data["created"])
            self.assertEqual(model_info["owned_by"], retrieve_data["owned_by"])