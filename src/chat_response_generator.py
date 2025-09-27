import time
import uuid
from typing import Dict, Any, List
from src.mock_data_handler import MockDataHandler

class ChatResponseGenerator:
    def __init__(self, mock_data_handler: MockDataHandler):
        self.mock_data_handler = mock_data_handler
    
    def generate_response(self, messages: List[Dict[str, str]], model: str, **kwargs) -> Dict[str, Any]:
        """
        生成模拟的Chat Completion API响应
        
        Args:
            messages: 消息列表，每个消息包含role和content
            model: 使用的模型
            **kwargs: 其他参数，如max_tokens, temperature, n等
            
        Returns:
            符合OpenAI Chat Completion API格式的响应
        """
        max_tokens = kwargs.get('max_tokens', 16)
        temperature = kwargs.get('temperature', 1.0)
        n = kwargs.get('n', 1)
        random_response = temperature > 0.5  # 根据temperature决定是否随机返回
        mock_data = kwargs.get('mock_data')  # 获取mock_data字段
        
        # 将messages转换为一个单一的提示文本，用于查找mock数据
        prompt = "\n".join([f"{msg['role']}: {msg['content']}" for msg in messages])
        
        # 生成响应
        choices = []
        total_completion_tokens = 0
        
        for i in range(n):
            # 尝试从jsonl数据中获取完整响应数据（包括reasoning）
            jsonl_data = self.mock_data_handler.get_jsonl_response(prompt, model, data_file=mock_data)
            
            if jsonl_data and 'response' in jsonl_data:
                response_text = jsonl_data['response']
            else:
                # 尝试从mock数据中获取响应
                response_text = self.mock_data_handler.get_response(prompt, model, random_response)
                
                # 如果没有找到mock数据，生成默认响应
                if not response_text:
                    response_text = self._generate_default_response(messages, model)
            
            # 应用max_tokens限制
            if max_tokens > 0:
                words = response_text.split()
                if len(words) > max_tokens:
                    response_text = ' '.join(words[:max_tokens])
            
            # 计算tokens数量（这里简单地将每个单词视为一个token）
            completion_tokens = len(response_text.split())
            total_completion_tokens += completion_tokens
            
            # 创建消息对象
            message_obj = {
                "role": "assistant",
                "content": response_text
            }
            
            # 如果有reasoning字段且不为空，则添加到消息对象中
            if jsonl_data and 'reasoning' in jsonl_data and jsonl_data['reasoning']:
                message_obj['reasoning'] = jsonl_data['reasoning']
            
            choices.append({
                "message": message_obj,
                "index": i,
                "logprobs": None,
                "finish_reason": "length" if len(response_text.split()) >= max_tokens else "stop"
            })
        
        # 构造最终响应
        prompt_tokens = sum([len(msg['content'].split()) for msg in messages])  # 简单地将每个单词视为一个token
        total_tokens = prompt_tokens + total_completion_tokens
        
        # 如果有usage字段，使用它，否则创建默认的
        usage = jsonl_data.get('usage', {}) if jsonl_data else {}
        if not usage:
            usage = {
                "prompt_tokens": prompt_tokens,
                "completion_tokens": total_completion_tokens,
                "total_tokens": total_tokens
            }
        
        return {
            "id": f"chatcmpl-{uuid.uuid4().hex[:20]}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model,
            "choices": choices,
            "usage": usage
        }
    
    def generate_streaming_chunks(self, messages: List[Dict[str, str]], model: str, **kwargs) -> List[Dict[str, Any]]:
        """
        生成流式输出的chat completion响应块
        
        Args:
            messages: 消息列表
            model: 使用的模型
            **kwargs: 其他参数
            
        Returns:
            流式响应块的列表
        """
        # 首先生成完整响应
        full_response = self.generate_response(messages, model, **kwargs)
        
        # 为每个选择生成流式响应块
        chunks = []
        
        for choice in full_response['choices']:
            content = choice['message']['content']
            # 将文本分割成多个块，模拟流式传输
            words = content.split()
            chunk_size = max(1, len(words) // 5)  # 将响应分成大约5个块
            
            for i in range(0, len(words), chunk_size):
                chunk_content = ' '.join(words[i:i+chunk_size])
                if i == 0:
                    chunk_content = chunk_content  # 第一个块不需要添加空格
                else:
                    chunk_content = ' ' + chunk_content  # 后续块前添加空格
                
                # 确定是否是最后一个块
                finish_reason = choice['finish_reason'] if i + chunk_size >= len(words) else None
                
                chunk = {
                    "id": full_response['id'],
                    "object": "chat.completion.chunk",
                    "created": full_response['created'],
                    "model": full_response['model'],
                    "choices": [{
                        "delta": {
                            "content": chunk_content if i > 0 else content
                        },
                        "index": choice['index'],
                        "logprobs": None,
                        "finish_reason": finish_reason
                    }]
                }
                chunks.append(chunk)
        
        return chunks
    
    def _generate_default_response(self, messages: List[Dict[str, str]], model: str) -> str:
        """
        生成默认的chat响应
        
        Args:
            messages: 消息列表
            model: 使用的模型
            
        Returns:
            默认的响应文本
        """
        # 获取最后一条用户消息
        user_messages = [msg for msg in messages if msg['role'] == 'user']
        if not user_messages:
            return f"This is a mock response from {model}. How can I assist you today?"
        
        last_message = user_messages[-1]['content'].lower()
        
        if "hello" in last_message or "你好" in last_message:
            return f"Hello! This is a mock response from {model}. How can I assist you today?"
        elif "how are you" in last_message or "你好吗" in last_message:
            return f"I'm doing well, thank you for asking! This is a mock response from {model}."
        elif "what is your name" in last_message or "你叫什么名字" in last_message:
            return f"I am a mock OpenAI Chat API service running on Flask. My model is {model}."
        else:
            return f"This is a mock response generated by {model} for your chat message."