import pytest
import json
import os
import tempfile
import uuid
from src.mock_data_handler import MockDataHandler

class TestMockDataHandler:
    """测试MockDataHandler类的功能"""
    
    @pytest.fixture
    def temp_data_dir(self):
        """创建临时数据目录"""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield temp_dir
    
    @pytest.fixture
    def mock_data_handler(self, temp_data_dir):
        """创建MockDataHandler实例"""
        return MockDataHandler(temp_data_dir)
    
    def test_get_jsonl_response_with_exact_match(self, mock_data_handler, temp_data_dir):
        """测试使用精确匹配获取JSONL响应"""
        # 创建测试JSONL文件
        model = "gpt-3.5-turbo"
        test_data = [
            {"message": "Hello!", "response": "Hi there!", "reasoning": "Simple greeting response"},
            {"message": "How are you?", "response": "I'm fine, thank you!", "reasoning": "Standard response to 'how are you?'"}
        ]
        
        data_file = os.path.join(temp_data_dir, f"{model}.jsonl")
        with open(data_file, 'w', encoding='utf-8') as f:
            for item in test_data:
                f.write(json.dumps(item, ensure_ascii=False) + '\n')
        
        # 测试精确匹配
        response = mock_data_handler.get_jsonl_response("Hello!", model)
        assert response is not None
        assert response["response"] == "Hi there!"
        assert response["reasoning"] == "Simple greeting response"
        
        response = mock_data_handler.get_jsonl_response("How are you?", model)
        assert response is not None
        assert response["response"] == "I'm fine, thank you!"
        
    def test_get_jsonl_response_with_random_response(self, mock_data_handler, temp_data_dir):
        """测试当没有精确匹配时随机返回数据"""
        # 创建测试JSONL文件
        model = "gpt-4"
        test_data = [
            {"message": "Hello!", "response": "Hi there!", "reasoning": "Simple greeting response"},
            {"message": "How are you?", "response": "I'm fine, thank you!", "reasoning": "Standard response to 'how are you?'"}
        ]
        
        data_file = os.path.join(temp_data_dir, f"{model}.jsonl")
        with open(data_file, 'w', encoding='utf-8') as f:
            for item in test_data:
                f.write(json.dumps(item, ensure_ascii=False) + '\n')
        
        # 测试没有精确匹配时返回随机数据
        # 由于是随机的，我们只能验证返回了有效的响应
        responses = set()
        for _ in range(10):  # 多次调用以增加获取不同响应的概率
            response = mock_data_handler.get_jsonl_response("Random query", model)
            assert response is not None
            assert "response" in response
            responses.add(response["response"])
        
        # 至少应该有一个响应
        assert len(responses) >= 1
    
    def test_get_jsonl_response_with_nonexistent_model(self, mock_data_handler):
        """测试获取不存在模型的响应"""
        response = mock_data_handler.get_jsonl_response("Hello!", "nonexistent-model")
        assert response is None
    
    def test_get_jsonl_response_with_invalid_json(self, mock_data_handler, temp_data_dir):
        """测试处理无效JSON格式的数据"""
        # 创建包含无效JSON的测试文件
        model = "gpt-3.5-turbo-instruct"
        data_file = os.path.join(temp_data_dir, f"{model}.jsonl")
        with open(data_file, 'w', encoding='utf-8') as f:
            f.write('{"message": "Valid JSON", "response": "This is valid"}\n')
            f.write('This is not valid JSON\n')
            f.write('{"message": "Another valid", "response": "Also valid"}\n')
        
        # 验证仍然能获取到有效响应
        response = mock_data_handler.get_jsonl_response("Valid JSON", model)
        assert response is not None
        assert response["response"] == "This is valid"
        
        response = mock_data_handler.get_jsonl_response("Another valid", model)
        assert response is not None
        assert response["response"] == "Also valid"
        
        # 测试随机获取
        response = mock_data_handler.get_jsonl_response("Random query", model)
        assert response is not None
    
    def test_get_jsonl_response_with_empty_file(self, mock_data_handler, temp_data_dir):
        """测试处理空文件"""
        model = "text-davinci-003"
        data_file = os.path.join(temp_data_dir, f"{model}.jsonl")
        open(data_file, 'w').close()  # 创建空文件
        
        response = mock_data_handler.get_jsonl_response("Hello!", model)
        assert response is None
    
    def test_get_jsonl_response_with_usage_data(self, mock_data_handler, temp_data_dir):
        """测试包含usage数据的响应"""
        model = "gpt-4"
        test_data = [
            {"message": "Count tokens", "response": "Token count test", "usage": {"prompt_tokens": 5, "completion_tokens": 4, "total_tokens": 9}}
        ]
        
        data_file = os.path.join(temp_data_dir, f"{model}.jsonl")
        with open(data_file, 'w', encoding='utf-8') as f:
            for item in test_data:
                f.write(json.dumps(item, ensure_ascii=False) + '\n')
        
        response = mock_data_handler.get_jsonl_response("Count tokens", model)
        assert response is not None
        assert "usage" in response
        assert response["usage"]["prompt_tokens"] == 5
        assert response["usage"]["completion_tokens"] == 4
        assert response["usage"]["total_tokens"] == 9
    
    def test_verify_mock_data_format(self, mock_data_handler):
        """验证实际mock_data目录中的数据格式是否正确"""
        # 使用实际的mock_data目录而不是临时目录
        # 这将验证我们之前重组和更新的mock数据格式是否正确
        actual_data_dir = "g:\\code\\mock_openai\\mock_data"
        handler = MockDataHandler(actual_data_dir)
        
        # 测试所有模型文件
        models = ["gpt-3.5-turbo", "gpt-3.5-turbo-instruct", "gpt-4", "text-davinci-002", "text-davinci-003"]
        
        for model in models:
            data_file = os.path.join(actual_data_dir, f"{model}.jsonl")
            assert os.path.exists(data_file), f"模型文件 {model}.jsonl 不存在"
            
            # 验证文件格式正确
            with open(data_file, 'r', encoding='utf-8') as f:
                line_count = 0
                for line in f:
                    line = line.strip()
                    if line:
                        line_count += 1
                        # 验证JSON格式正确
                        data = json.loads(line)
                        # 验证必要字段存在
                        assert "message" in data
                        assert "response" in data
                        # reasoning字段在某些模型中可能不存在
                        # 验证usage字段存在且格式正确
                        if "usage" in data:
                            assert isinstance(data["usage"], dict)
                            assert "prompt_tokens" in data["usage"]
                            assert "completion_tokens" in data["usage"]
                            assert "total_tokens" in data["usage"]
            
            # 验证每个模型至少有5条测试数据
            assert line_count >= 5, f"模型 {model} 的测试数据不足5条，实际有 {line_count} 条"
            
    def test_data_without_reasoning(self, temp_data_dir):
        """测试处理不包含reasoning字段的数据"""
        # 创建一个不包含reasoning字段的jsonl文件
        test_file = os.path.join(temp_data_dir, "test-no-reasoning.jsonl")
        with open(test_file, "w", encoding="utf-8") as f:
            f.write('{"message": "test message", "response": "test response", "usage": {"prompt_tokens": 5, "completion_tokens": 10, "total_tokens": 15}}\n')
            
        handler = MockDataHandler(temp_data_dir)
        result = handler.get_jsonl_response("test message", "test-model", test_file)
        
        # 验证结果包含response字段但不包含reasoning字段
        assert result is not None
        assert "response" in result
        assert result["response"] == "test response"
        assert "reasoning" not in result
        assert "usage" in result
    
    def test_specific_data_file(self, temp_data_dir):
        """测试支持指定的数据文件路径"""
        # 创建两个不同的jsonl文件
        default_file = os.path.join(temp_data_dir, "test-model.jsonl")
        specific_file = os.path.join(temp_data_dir, "specific-data.jsonl")
        
        with open(default_file, "w", encoding="utf-8") as f:
            f.write('{"message": "test message", "response": "default response"}\n')
            
        with open(specific_file, "w", encoding="utf-8") as f:
            f.write('{"message": "test message", "response": "specific response"}\n')
        
        handler = MockDataHandler(temp_data_dir)
        
        # 使用默认文件
        default_result = handler.get_jsonl_response("test message", "test-model")
        assert default_result["response"] == "default response"
        
        # 使用指定文件
        specific_result = handler.get_jsonl_response("test message", "test-model", specific_file)
        assert specific_result["response"] == "specific response"
        
        # 测试不存在的文件
        non_existent_result = handler.get_jsonl_response("test message", "test-model", "non-existent.jsonl")
        assert non_existent_result is None