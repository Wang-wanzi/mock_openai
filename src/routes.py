from flask import Blueprint, request, jsonify, Response
import time
import json
import os
import random

from src.config import AVAILABLE_MODELS, MOCK_DATA_DIR
from src.mock_data_handler import MockDataHandler
from src.response_generator import ResponseGenerator
from src.chat_response_generator import ChatResponseGenerator

# 创建API蓝图
api_bp = Blueprint('api', __name__, url_prefix='/v1')

# 初始化处理器
mock_data_handler = MockDataHandler(MOCK_DATA_DIR)
response_generator = ResponseGenerator(mock_data_handler)
chat_response_generator = ChatResponseGenerator(mock_data_handler)

@api_bp.route('/completions', methods=['POST'])
def completions():
    """处理completion请求，支持流式和非流式输出"""
    # 验证请求数据
    if not request.is_json:
        return jsonify({"error": {"message": "Invalid JSON", "type": "invalid_request_error"}}), 400
    
    data = request.get_json()
    
    # 验证必需参数
    if 'model' not in data:
        return jsonify({"error": {"message": "Missing required parameter 'model'", "type": "invalid_request_error"}}), 400
    
    if 'prompt' not in data:
        return jsonify({"error": {"message": "You must provide a prompt.", "type": "invalid_request_error"}}), 400
    
    model = data['model']
    
    # 验证模型是否可用
    if model not in AVAILABLE_MODELS:
        return jsonify({"error": {"message": f"The model {model} does not exist.", "type": "invalid_request_error", "param": "model", "code": "model_not_found"}}), 404
    
    # 提取可选参数
    max_tokens = data.get('max_tokens', 50)
    temperature = data.get('temperature', 0.7)
    stream = data.get('stream', False)
    mock_data = data.get('mock_data')
    
    # 验证mock_data文件存在性
    if mock_data:
        # 检查mock_data是否是完整路径
        if os.path.isabs(mock_data):
            mock_data_path = mock_data
        else:
            mock_data_path = os.path.join(MOCK_DATA_DIR, mock_data)
        
        if not os.path.isfile(mock_data_path):
            return jsonify({"error": {"message": f"Mock data file '{mock_data}' not found.", "type": "invalid_request_error"}}), 400
    
    # 处理流式请求
    if stream:
        def generate_stream():
            chunks = response_generator.generate_streaming_chunks(
                prompt=data['prompt'],
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                n=data.get('n', 1)  # 传递n参数
            )
            
            for chunk in chunks:
                yield f"data: {json.dumps(chunk)}\n\n"
                time.sleep(0.1)  # 模拟网络延迟
            
            # 添加结束标志
            yield "data: [DONE]\n\n"
        
        # 确保content_type与测试期望匹配
        return Response(generate_stream(), content_type='text/event-stream')
    
    # 处理非流式请求
    # 提取n参数并传递给响应生成器
    n = data.get('n', 1)
    
    response = response_generator.generate_response(
        prompt=data['prompt'],
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        n=n
    )
    
    return jsonify(response)

@api_bp.route('/models', methods=['GET'])
def models():
    """获取可用模型列表"""
    models_list = []
    
    for model in AVAILABLE_MODELS:
        models_list.append({
            "id": model,
            "object": "model",
            "created": int(time.time()),
            "owned_by": "openai"
        })
    
    return jsonify({
        "object": "list",
        "data": models_list
    })

@api_bp.route('/models/<model_id>', methods=['GET'])
def get_model(model_id):
    """获取特定模型的详细信息"""
    if model_id not in AVAILABLE_MODELS:
        return jsonify({"error": {"message": f"The model {model_id} does not exist.", "type": "invalid_request_error", "param": "model", "code": "model_not_found"}}), 404
    
    return jsonify({
        "id": model_id,
        "object": "model",
        "created": int(time.time()),
        "owned_by": "openai"
    })

@api_bp.route('/chat/completions', methods=['POST'])
def chat_completions():
    """处理chat completion请求，支持流式和非流式输出"""
    # 验证请求数据
    if not request.is_json:
        return jsonify({"error": {"message": "Invalid JSON", "type": "invalid_request_error"}}), 400
    
    data = request.get_json()
    
    # 验证必需参数
    if 'model' not in data:
        return jsonify({"error": {"message": "Missing required parameter 'model'", "type": "invalid_request_error"}}), 400
    
    if 'messages' not in data:
        return jsonify({"error": {"message": "Missing required parameter 'messages'", "type": "invalid_request_error"}}), 400
    
    if not isinstance(data['messages'], list):
        return jsonify({"error": {"message": "'messages' must be a list", "type": "invalid_request_error"}}), 400
    
    # 验证messages列表中的每个元素
    for msg in data['messages']:
        if not isinstance(msg, dict) or 'role' not in msg or 'content' not in msg:
            return jsonify({"error": {"message": "Each message must have 'role' and 'content'", "type": "invalid_request_error"}}), 400
        
        if msg['role'] not in ['system', 'user', 'assistant', 'function']:
            return jsonify({"error": {"message": "Message role must be one of: system, user, assistant, function", "type": "invalid_request_error"}}), 400
    
    model = data['model']
    messages = data['messages']
    
    # 验证模型是否可用
    if model not in AVAILABLE_MODELS:
        return jsonify({"error": {"message": f"The model {model} does not exist.", "type": "invalid_request_error", "param": "model", "code": "model_not_found"}}), 404
    
    # 提取可选参数
    max_tokens = data.get('max_tokens', 50)
    temperature = data.get('temperature', 0.7)
    stream = data.get('stream', False)
    mock_data = data.get('mock_data')
    
    # 验证mock_data文件存在性
    if mock_data:
        mock_data_path = os.path.join(MOCK_DATA_DIR, mock_data)
        if not os.path.isfile(mock_data_path):
            return jsonify({"error": {"message": f"Mock data file '{mock_data}' not found.", "type": "invalid_request_error"}}), 400
    
    # 处理流式请求
    if stream:
        def generate_stream():
            chunks = chat_response_generator.generate_streaming_chunks(
                messages=messages,
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                n=data.get('n', 1),  # 传递n参数
                mock_data=mock_data
            )
            
            for chunk in chunks:
                yield f"data: {json.dumps(chunk)}\n\n"
                time.sleep(0.1)  # 模拟网络延迟
            
            # 添加结束标志
            yield "data: [DONE]\n\n"
        
        # 确保content_type与测试期望匹配
        return Response(generate_stream(), content_type='text/event-stream')
    
    # 处理非流式请求
    # 提取n参数并传递给响应生成器
    n = data.get('n', 1)
    
    response = chat_response_generator.generate_response(
        messages=messages,
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
        n=n,
        mock_data=mock_data
    )
    
    return jsonify(response)