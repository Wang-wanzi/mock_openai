import json
from tests.conftest import BaseTestCase

class TestCompletions(BaseTestCase):
    """测试completions端点的功能"""
    
    def test_completions_endpoint_exists(self):
        """测试completions端点是否存在"""
        response = self.client.post('/v1/completions')
        # 即使请求无效，也应该返回400而不是404
        self.assertNotEqual(response.status_code, 404)
    
    def test_completions_missing_prompt(self):
        """测试缺少prompt参数的情况"""
        response = self.client.post('/v1/completions', json={"model": "gpt-3.5-turbo-instruct"})
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn("error", data)
        self.assertEqual(data["error"]["message"], "You must provide a prompt.")
    
    def test_completions_invalid_model(self):
        """测试使用无效模型的情况"""
        response = self.client.post('/v1/completions', json={"model": "invalid-model", "prompt": "Hello!"})
        self.assertEqual(response.status_code, 404)
        data = json.loads(response.data)
        self.assertIn("error", data)
        self.assertEqual(data["error"]["message"], "The model invalid-model does not exist.")
    
    def test_completions_successful_request(self):
        """测试成功的completions请求"""
        response = self.client.post('/v1/completions', json={
            "model": "gpt-3.5-turbo-instruct",
            "prompt": "Hello!",
            "max_tokens": 50
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        # 验证响应结构
        self.assertIn("id", data)
        self.assertIn("object", data)
        self.assertEqual(data["object"], "text_completion")
        self.assertIn("created", data)
        self.assertIn("model", data)
        self.assertEqual(data["model"], "gpt-3.5-turbo-instruct")
        self.assertIn("choices", data)
        self.assertIsInstance(data["choices"], list)
        self.assertGreaterEqual(len(data["choices"]), 1)
        self.assertIn("usage", data)
        
        # 验证choices中的每个选项
        for choice in data["choices"]:
            self.assertIn("text", choice)
            self.assertIn("index", choice)
            self.assertIn("logprobs", choice)
            self.assertIn("finish_reason", choice)
        
        # 验证usage信息
        usage = data["usage"]
        self.assertIn("prompt_tokens", usage)
        self.assertIn("completion_tokens", usage)
        self.assertIn("total_tokens", usage)
    
    def test_completions_with_max_tokens(self):
        """测试使用max_tokens参数的情况"""
        response = self.client.post('/v1/completions', json={
            "model": "gpt-3.5-turbo-instruct",
            "prompt": "Hello!",
            "max_tokens": 5
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        # 验证响应文本长度不超过max_tokens
        for choice in data["choices"]:
            words = choice["text"].split()
            self.assertLessEqual(len(words), 5)
    
    def test_completions_with_n_parameter(self):
        """测试使用n参数（生成多个响应）的情况"""
        response = self.client.post('/v1/completions', json={
            "model": "gpt-3.5-turbo-instruct",
            "prompt": "Hello!",
            "n": 3
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        # 验证生成了指定数量的响应
        self.assertEqual(len(data["choices"]), 3)
    
    def test_completions_streaming(self):
        """测试流式输出功能"""
        response = self.client.post('/v1/completions', json={
            "model": "gpt-3.5-turbo-instruct",
            "prompt": "Hello!",
            "stream": True
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content_type, 'text/event-stream')
        
        # 验证响应内容
        data = response.data.decode('utf-8')
        lines = data.split('\n\n')
        
        # 检查是否有多个数据块
        data_chunks = [line for line in lines if line.startswith('data: ') and line != 'data: [DONE]']
        self.assertGreaterEqual(len(data_chunks), 1)
        
        # 检查最后一行是否为结束标志
        self.assertTrue(any(line == 'data: [DONE]' for line in lines))
        
        # 验证每个数据块的格式
        for chunk in data_chunks:
            # 去除data:前缀
            json_data = chunk[6:]
            try:
                parsed_data = json.loads(json_data)
                self.assertIn("id", parsed_data)
                self.assertIn("object", parsed_data)
                self.assertEqual(parsed_data["object"], "text_completion.chunk")
                self.assertIn("choices", parsed_data)
                self.assertIsInstance(parsed_data["choices"], list)
            except json.JSONDecodeError:
                self.fail(f"Invalid JSON in chunk: {chunk}")