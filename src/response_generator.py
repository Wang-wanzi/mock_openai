import time
import uuid
import time
from typing import Dict, Any, List
from src.mock_data_handler import MockDataHandler

class ResponseGenerator:
    def __init__(self, mock_data_handler: MockDataHandler):
        self.mock_data_handler = mock_data_handler
    
    def generate_response(self, prompt: str, model: str, **kwargs) -> Dict[str, Any]:
        """
        生成模拟的API响应
        
        Args:
            prompt: 用户输入的提示
            model: 使用的模型
            **kwargs: 其他参数，如max_tokens, temperature, top_p, n, stop等
            
        Returns:
            符合OpenAI API格式的响应
        """
        max_tokens = kwargs.get('max_tokens', 16)
        temperature = kwargs.get('temperature', 1.0)
        n = kwargs.get('n', 1)
        stop = kwargs.get('stop', None)
        random_response = temperature > 0.5  # 根据temperature决定是否随机返回
        
        # 生成响应
        choices = []
        total_completion_tokens = 0
        
        for i in range(n):
            # 尝试从jsonl数据中获取完整响应数据（包括reasoning）
            jsonl_data = self.mock_data_handler.get_jsonl_response(prompt, model)
            
            if jsonl_data and 'response' in jsonl_data:
                response_text = jsonl_data['response']
            else:
                # 尝试从mock数据中获取响应
                response_text = self.mock_data_handler.get_response(prompt, model, random_response)
                
                # 如果没有找到mock数据，生成默认响应
                if not response_text:
                    response_text = self._generate_default_response(prompt, model)
            
            # 应用max_tokens限制
            if max_tokens > 0:
                words = response_text.split()
                if len(words) > max_tokens:
                    response_text = ' '.join(words[:max_tokens])
            
            # 应用stop参数
            if stop:
                if isinstance(stop, str):
                    stop_words = [stop]
                elif isinstance(stop, list):
                    stop_words = stop
                else:
                    stop_words = []
                
                for stop_word in stop_words:
                    if stop_word in response_text:
                        response_text = response_text.split(stop_word)[0]
                        break
            
            # 计算tokens数量（这里简单地将每个单词视为一个token）
            completion_tokens = len(response_text.split())
            total_completion_tokens += completion_tokens
            
            # 创建choice对象
            choice = {
                "text": response_text,
                "index": i,
                "logprobs": None,
                "finish_reason": "length" if len(response_text.split()) >= max_tokens else "stop"
            }
            
            # 如果有reasoning字段且不为空，则添加到choice中
            if jsonl_data and 'reasoning' in jsonl_data and jsonl_data['reasoning']:
                choice['reasoning'] = jsonl_data['reasoning']
            
            choices.append(choice)
        
        # 构造最终响应
        prompt_tokens = len(prompt.split())  # 简单地将每个单词视为一个token
        total_tokens = prompt_tokens + total_completion_tokens
        
        # 如果有usage字段，使用它，否则创建默认的
        usage = jsonl_data.get('usage', {})
        if not usage:
            usage = {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": total_completion_tokens,
                "total_tokens": total_tokens
            }
        
        return {
            "id": f"cmpl-{uuid.uuid4().hex[:20]}",
            "object": "text_completion",
            "created": int(time.time()),
            "model": model,
            "choices": choices,
            "usage": usage
        }
    
    def generate_streaming_chunks(self, prompt: str, model: str, **kwargs) -> List[Dict[str, Any]]:
        """
        生成流式输出的响应块
        
        Args:
            prompt: 用户输入的提示
            model: 使用的模型
            **kwargs: 其他参数
            
        Returns:
            流式响应块的列表
        """
        # 首先生成完整响应
        full_response = self.generate_response(prompt, model, **kwargs)
        
        # 为每个选择生成流式响应块
        chunks = []
        
        for choice in full_response['choices']:
            text = choice['text']
            # 将文本分割成多个块，模拟流式传输
            words = text.split()
            chunk_size = max(1, len(words) // 5)  # 将响应分成大约5个块
            
            for i in range(0, len(words), chunk_size):
                chunk_text = ' '.join(words[i:i+chunk_size])
                if i == 0:
                    chunk_text = chunk_text  # 第一个块不需要添加空格
                else:
                    chunk_text = ' ' + chunk_text  # 后续块前添加空格
                
                # 确定是否是最后一个块
                finish_reason = choice['finish_reason'] if i + chunk_size >= len(words) else None
                
                chunk = {
                    "id": full_response['id'],
                    "object": "text_completion.chunk",
                    "created": full_response['created'],
                    "model": full_response['model'],
                    "choices": [{
                        "text": chunk_text,
                        "index": choice['index'],
                        "logprobs": None,
                        "finish_reason": finish_reason
                    }]
                }
                chunks.append(chunk)
        
        return chunks
    
    def _generate_default_response(self, prompt: str, model: str) -> str:
        """
        生成默认响应
        
        Args:
            prompt: 用户输入的提示
            model: 使用的模型
            
        Returns:
            默认的响应文本
        """
        if "hello" in prompt.lower() or "你好" in prompt:
            return f"Hello! This is a mock response from {model}. How can I assist you today?"
        elif "how are you" in prompt.lower() or "你好吗" in prompt:
            return f"I'm doing well, thank you for asking! This is a mock response from {model}."
        elif "what is your name" in prompt.lower() or "你叫什么名字" in prompt:
            return f"I am a mock OpenAI API service running on Flask. My model is {model}."
        else:
            return f"This is a mock response generated by {model} for your prompt."