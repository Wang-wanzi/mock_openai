import os
import json
import random
from typing import Dict, Any, Optional
import hashlib

class MockDataHandler:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        # 确保数据目录存在
        os.makedirs(data_dir, exist_ok=True)
        
    def get_response(self, prompt: str, model: str, random_response: bool = False) -> Optional[str]:
        """
        根据提示和模型获取响应
        
        Args:
            prompt: 用户输入的提示
            model: 使用的模型
            random_response: 是否随机返回响应
            
        Returns:
            模拟的响应文本，如果没有找到匹配的响应则返回None
        """
        # 生成提示的哈希值，用于作为文件名
        prompt_hash = self._get_prompt_hash(prompt)
        model_dir = os.path.join(self.data_dir, model)
        os.makedirs(model_dir, exist_ok=True)
        
        # 查找特定于提示的响应文件
        prompt_file = os.path.join(model_dir, f"{prompt_hash}.json")
        
        if os.path.exists(prompt_file):
            with open(prompt_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                responses = data.get('responses', [])
                if responses:
                    if random_response:
                        return random.choice(responses)
                    return responses[0]
        
        # 如果没有找到特定于提示的响应，查找通用响应
        generic_file = os.path.join(model_dir, "generic.json")
        if os.path.exists(generic_file):
            with open(generic_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                responses = data.get('responses', [])
                if responses:
                    if random_response:
                        return random.choice(responses)
                    return responses[0]
        
        return None
    
    def save_response(self, prompt: str, model: str, response: str) -> None:
        """
        保存提示和响应的对应关系
        
        Args:
            prompt: 用户输入的提示
            model: 使用的模型
            response: 要保存的响应
        """
        prompt_hash = self._get_prompt_hash(prompt)
        model_dir = os.path.join(self.data_dir, model)
        os.makedirs(model_dir, exist_ok=True)
        
        prompt_file = os.path.join(model_dir, f"{prompt_hash}.json")
        
        # 如果文件已存在，读取现有响应
        if os.path.exists(prompt_file):
            with open(prompt_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                responses = data.get('responses', [])
                # 避免重复添加相同的响应
                if response not in responses:
                    responses.append(response)
        else:
            data = {'prompt': prompt, 'responses': [response]}
        
        # 保存更新后的响应
        with open(prompt_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def _get_prompt_hash(self, prompt: str) -> str:
        """
        生成提示的哈希值，用于作为文件名
        
        Args:
            prompt: 用户输入的提示
            
        Returns:
            提示的哈希值
        """
        return hashlib.md5(prompt.encode('utf-8')).hexdigest()