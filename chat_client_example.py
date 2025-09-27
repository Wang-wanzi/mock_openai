import requests
import json
import time

# API基础URL
BASE_URL = "http://localhost:5000/v1"

# 等待服务器启动
print("请确保服务器已启动 (python app.py)")
print("3秒后开始测试...")
time.sleep(3)

# 获取模型列表
def get_models():
    print("\n===== 获取可用模型列表 ====")
    try:
        response = requests.get(f"{BASE_URL}/models")
        if response.status_code == 200:
            data = response.json()
            print("可用模型：")
            for model in data['data']:
                print(f"- {model['id']}")
        else:
            print(f"获取模型列表失败: {response.status_code}")
            print(f"错误信息: {response.text}")
    except Exception as e:
        print(f"请求异常: {str(e)}")

# 测试非流式chat completion请求
def test_non_streaming_chat_completion():
    print("\n===== 测试1: 非流式基本chat请求 ====")
    try:
        start_time = time.time()
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers={"Content-Type": "application/json"},
            json={
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "user", "content": "Hello!"
                }]
            }
        )
        end_time = time.time()
        
        print(f"发送非流式请求: model=gpt-3.5-turbo, prompt=Hello!")
        print(f"请求耗时: {end_time - start_time:.2f}秒")
        
        if response.status_code == 200:
            data = response.json()
            print("响应结果:")
            print(f"ID: {data['id']}")
            print(f"模型: {data['model']}")
            print(f"生成时间: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(data['created']))}")
            if 'usage' in data:
                print(f"使用统计: {data['usage']['prompt_tokens']}提示词tokens, {data['usage']['completion_tokens']}完成tokens, 共{data['usage']['total_tokens']}tokens")
            print("生成内容:")
            for i, choice in enumerate(data['choices']):
                print(f"选项 {i+1}: {choice['message']['content']}")
                print(f"  结束原因: {choice['finish_reason']}")
        else:
            print(f"请求失败: {response.status_code}")
            print(f"错误信息: {response.text}")
    except Exception as e:
        print(f"请求异常: {str(e)}")

# 测试多消息chat completion请求
def test_multi_message_chat_completion():
    print("\n===== 测试2: 多消息chat请求 ====")
    try:
        start_time = time.time()
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers={"Content-Type": "application/json"},
            json={
                "model": "gpt-4",
                "messages": [
                    {"role": "system", "content": "你是一个AI助手"},
                    {"role": "user", "content": "什么是人工智能？"}
                ]
            }
        )
        end_time = time.time()
        
        print(f"发送非流式请求: model=gpt-4, 包含system和user消息")
        print(f"请求耗时: {end_time - start_time:.2f}秒")
        
        if response.status_code == 200:
            data = response.json()
            print("响应结果:")
            print(f"ID: {data['id']}")
            print(f"模型: {data['model']}")
            print(f"生成内容:")
            for i, choice in enumerate(data['choices']):
                print(f"选项 {i+1}: {choice['message']['content']}")
        else:
            print(f"请求失败: {response.status_code}")
            print(f"错误信息: {response.text}")
    except Exception as e:
        print(f"请求异常: {str(e)}")

# 测试多响应chat completion请求
def test_multi_response_chat_completion():
    print("\n===== 测试3: 多响应chat请求 ====")
    try:
        start_time = time.time()
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers={"Content-Type": "application/json"},
            json={
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "user", "content": "讲一个笑话"}
                ],
                "n": 2
            }
        )
        end_time = time.time()
        
        print(f"发送非流式请求: model=gpt-3.5-turbo, prompt=讲一个笑话, n=2")
        print(f"请求耗时: {end_time - start_time:.2f}秒")
        
        if response.status_code == 200:
            data = response.json()
            print("响应结果:")
            print(f"ID: {data['id']}")
            print(f"模型: {data['model']}")
            print(f"生成内容 ({len(data['choices'])}个响应):")
            for i, choice in enumerate(data['choices']):
                print(f"选项 {i+1}: {choice['message']['content']}")
        else:
            print(f"请求失败: {response.status_code}")
            print(f"错误信息: {response.text}")
    except Exception as e:
        print(f"请求异常: {str(e)}")

# 测试使用不存在的模型
def test_invalid_model():
    print("\n===== 测试4: 使用不存在的模型 ====")
    try:
        start_time = time.time()
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers={"Content-Type": "application/json"},
            json={
                "model": "invalid-model",
                "messages": [
                    {"role": "user", "content": "Hello!"
                }]
            }
        )
        end_time = time.time()
        
        print(f"发送非流式请求: model=invalid-model, prompt=Hello!")
        print(f"请求耗时: {end_time - start_time:.2f}秒")
        
        if response.status_code != 200:
            print(f"请求失败 (预期行为): {response.status_code}")
            error_data = response.json()
            print(f"错误信息: {error_data}")
        else:
            print("警告: 使用无效模型的请求居然成功了！")
    except Exception as e:
        print(f"请求异常: {str(e)}")

# 测试缺少必要参数
def test_missing_parameters():
    print("\n===== 测试5: 缺少必要参数 ====")
    try:
        # 缺少messages参数
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers={"Content-Type": "application/json"},
            json={"model": "gpt-3.5-turbo"}
        )
        
        print(f"发送缺少messages参数的请求")
        if response.status_code != 200:
            print(f"请求失败 (预期行为): {response.status_code}")
            error_data = response.json()
            print(f"错误信息: {error_data['error']['message']}")
        else:
            print("警告: 缺少messages参数的请求居然成功了！")
            
        # messages格式错误
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers={"Content-Type": "application/json"},
            json={
                "model": "gpt-3.5-turbo",
                "messages": {"role": "user", "content": "Hello!"}
            }
        )
        
        print(f"发送messages格式错误的请求")
        if response.status_code != 200:
            print(f"请求失败 (预期行为): {response.status_code}")
            error_data = response.json()
            print(f"错误信息: {error_data['error']['message']}")
        else:
            print("警告: messages格式错误的请求居然成功了！")
            
    except Exception as e:
        print(f"请求异常: {str(e)}")

# 运行所有测试
def run_all_tests():
    get_models()
    test_non_streaming_chat_completion()
    test_multi_message_chat_completion()
    test_multi_response_chat_completion()
    test_invalid_model()
    test_missing_parameters()
    print("\n测试完成!")

if __name__ == "__main__":
    run_all_tests()