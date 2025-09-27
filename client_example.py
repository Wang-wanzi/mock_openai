import requests
import json
import time

# 设置API基础URL
base_url = "http://localhost:5000/v1"

# 创建常规completion请求
def create_completion(prompt, model="gpt-3.5-turbo-instruct", max_tokens=16):
    """发送非流式completion请求"""
    url = f"{base_url}/completions"
    headers = {"Content-Type": "application/json"}
    data = {
        "model": model,
        "prompt": prompt,
        "max_tokens": max_tokens
    }
    
    print(f"发送非流式请求: model={model}, prompt={prompt}")
    start_time = time.time()
    response = requests.post(url, headers=headers, data=json.dumps(data))
    end_time = time.time()
    
    print(f"请求耗时: {end_time - start_time:.2f}秒")
    if response.status_code == 200:
        result = response.json()
        print("响应结果:")
        print(f"ID: {result['id']}")
        print(f"模型: {result['model']}")
        print(f"生成时间: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(result['created']))}")
        print(f"使用统计: {result['usage']['prompt_tokens']}提示词tokens, {result['usage']['completion_tokens']}完成tokens, 共{result['usage']['total_tokens']}tokens")
        print("生成内容:")
        for i, choice in enumerate(result['choices']):
            print(f"选项 {i+1}: {choice['text'].strip()}")
            print(f"  结束原因: {choice['finish_reason']}")
    else:
        print(f"请求失败: {response.status_code}")
        try:
            error_data = response.json()
            print(f"错误信息: {error_data}")
        except:
            print(f"响应内容: {response.text}")
    
    return response

# 创建流式completion请求
def create_streaming_completion(prompt, model="gpt-3.5-turbo-instruct", max_tokens=16):
    """发送流式completion请求"""
    url = f"{base_url}/completions"
    headers = {"Content-Type": "application/json"}
    data = {
        "model": model,
        "prompt": prompt,
        "max_tokens": max_tokens,
        "stream": True
    }
    
    print(f"发送流式请求: model={model}, prompt={prompt}")
    
    try:
        # 使用stream=True参数开启流式请求
        with requests.post(url, headers=headers, data=json.dumps(data), stream=True) as response:
            if response.status_code == 200:
                print("开始接收流式响应...")
                full_response = ""
                chunk_count = 0
                
                # 逐行读取响应内容
                for line in response.iter_lines():
                    if line:
                        # 解码行并处理
                        decoded_line = line.decode('utf-8')
                        if decoded_line.startswith('data: '):
                            # 去除'data: '前缀
                            data_part = decoded_line[6:]
                            
                            # 检查是否是结束标志
                            if data_part == '[DONE]':
                                print("\n流式响应结束")
                                break
                            
                            try:
                                # 解析JSON数据
                                chunk_data = json.loads(data_part)
                                chunk_count += 1
                                
                                if 'choices' in chunk_data and chunk_data['choices']:
                                    chunk_text = chunk_data['choices'][0].get('text', '')
                                    full_response += chunk_text
                                    
                                    # 实时打印接收到的内容
                                    print(chunk_text, end='', flush=True)
                            except json.JSONDecodeError:
                                print(f"\n解析错误: {data_part}")
                
                print(f"\n共接收 {chunk_count} 个数据块")
                print(f"完整响应: {full_response.strip()}")
            else:
                print(f"请求失败: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"错误信息: {error_data}")
                except:
                    print(f"响应内容: {response.text}")
    except Exception as e:
        print(f"请求异常: {e}")

# 列出可用模型
def list_available_models():
    """列出所有可用的模型"""
    url = f"{base_url}/models"
    
    print("获取可用模型列表...")
    response = requests.get(url)
    
    if response.status_code == 200:
        result = response.json()
        print(f"找到 {len(result['data'])} 个可用模型:")
        for model in result['data']:
            print(f"- {model['id']}")
    else:
        print(f"请求失败: {response.status_code}")
    
    return response

# 主函数，展示不同的使用示例
if __name__ == "__main__":
    print("===== Mock OpenAI API 测试客户端 =====")
    
    # 列出可用模型
    list_available_models()
    
    print("\n===== 测试1: 非流式基本请求 ====")
    create_completion("Hello!", model="gpt-3.5-turbo-instruct", max_tokens=50)
    
    print("\n===== 测试2: 非流式多响应请求 ====")
    create_completion("What is AI?", model="text-davinci-003", max_tokens=50)
    
    print("\n===== 测试3: 流式请求 ====")
    create_streaming_completion("Explain machine learning in simple terms.", model="text-davinci-002", max_tokens=100)
    
    print("\n===== 测试4: 使用不存在的模型 ====")
    create_completion("Hello!", model="invalid-model", max_tokens=50)
    
    print("\n===== 测试5: 缺少提示词 ====")
    create_completion("", model="gpt-3.5-turbo-instruct", max_tokens=50)
    
    print("\n测试完成!")