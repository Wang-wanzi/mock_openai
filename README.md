# Mock OpenAI Completion API

这是一个使用Python Flask框架实现的完整模拟OpenAI Completion API的服务。它提供了与OpenAI API相同的接口和响应格式，可以用于开发和测试环境，而不需要实际调用OpenAI的API。

## 功能特点

- 支持流式和非流式输出，严格符合OpenAI API标准格式
- 支持多种模型（gpt-3.5-turbo-instruct, text-davinci-003, text-davinci-002）
- 支持常见参数：prompt, model, max_tokens, temperature, top_p, n, stop等
- 提供`/v1/models`端点以列出和获取模型信息
- 从`mock_data`目录读取和返回自定义响应
- 支持根据用户输入返回指定内容，也支持随机返回
- 完整的单元测试支持
- 模块化的项目结构设计

## 项目结构

```
mock_openai/
├── app.py                 # 服务启动入口
├── client_example.py      # 客户端使用示例
├── requirements.txt       # 项目依赖
├── README.md              # 项目说明文档
├── src/                   # 源代码目录
│   ├── __init__.py
│   ├── config.py          # 配置文件
│   ├── mock_data_handler.py # Mock数据处理模块
│   ├── response_generator.py # 响应生成模块
│   └── routes.py          # API路由定义
├── tests/                 # 测试目录
│   ├── __init__.py
│   ├── conftest.py        # 测试配置和fixtures
│   ├── test_completions.py # Completions端点测试
│   └── test_models.py     # Models端点测试
└── mock_data/             # Mock数据目录
    ├── gpt-3.5-turbo-instruct/
    │   ├── generic.json
    │   └── [prompt_hash].json
    ├── text-davinci-003/
    │   └── generic.json
    └── text-davinci-002/
        └── generic.json
```

## 安装指南

1. 确保已安装Python 3.7或更高版本

2. 安装依赖

```bash
pip install -r requirements.txt
```

3. 运行服务

```bash
python app.py
```

服务将在`http://localhost:5000`上启动

## API 使用示例

### 1. 创建Completion（非流式）

```bash
curl -X POST http://localhost:5000/v1/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "gpt-3.5-turbo-instruct", "prompt": "Hello!", "max_tokens": 50}'
```

### 2. 创建Completion（流式）

```bash
curl -X POST http://localhost:5000/v1/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "gpt-3.5-turbo-instruct", "prompt": "Hello!", "max_tokens": 50, "stream": true}'
```

### 3. 列出所有模型

```bash
curl http://localhost:5000/v1/models
```

### 4. 获取特定模型信息

```bash
curl http://localhost:5000/v1/models/gpt-3.5-turbo-instruct
```

## 使用Python客户端示例

项目中包含了一个完整的客户端示例`client_example.py`，展示了如何使用这个模拟API进行非流式和流式请求：

```bash
python client_example.py
```

## 自定义Mock数据

### 添加特定提示的响应

1. 确定提示文本，例如："What is your name?"
2. 计算提示的MD5哈希值（可以使用任何MD5工具或在线服务）
3. 在相应的模型目录下创建一个以哈希值命名的JSON文件，例如：`mock_data/gpt-3.5-turbo-instruct/[hash_value].json`
4. 在文件中添加如下内容：

```json
{
  "prompt": "What is your name?",
  "responses": [
    "My name is MockAI.",
    "I am a mock OpenAI API service.",
    "I don't have a specific name, but I'm here to help!"
  ]
}
```

### 修改通用响应

您可以修改`mock_data/[model_name]/generic.json`文件，添加或修改通用响应内容。当没有找到特定于提示的响应时，系统将使用这些通用响应。

## 运行测试

项目包含了完整的单元测试，您可以使用pytest运行测试：

```bash
pytest
```

## 支持的参数

### Completions端点支持的参数

- `model`（必需）：要使用的模型ID
- `prompt`（必需）：生成完成的提示
- `max_tokens`：生成的最大token数量，默认为16
- `temperature`：控制输出的随机性，值越高越随机，默认为1.0
- `top_p`：控制多样性，默认为1.0
- `n`：为每个提示生成的完成次数，默认为1
- `stream`：是否使用流式输出，默认为false
- `stop`：停止生成的序列
- `presence_penalty`：惩罚新token的存在，默认为0
- `frequency_penalty`：惩罚token的频率，默认为0
- `best_of`：生成多个完成并返回最佳结果，默认为1
- `logprobs`：返回最可能的token及其概率，默认为null
- `echo`：是否回显提示，默认为false
- `user`：用户ID，默认为null

## 配置选项

您可以在`src/config.py`文件中修改以下配置：

- `AVAILABLE_MODELS`：可用的模型列表
- `SERVER_HOST`：服务主机，默认为'0.0.0.0'
- `SERVER_PORT`：服务端口，默认为5000
- `SERVER_DEBUG`：是否启用调试模式，默认为True
- `MOCK_DATA_DIR`：Mock数据目录，默认为'mock_data'

## 注意事项

- 这只是一个模拟服务，不包含实际的AI模型
- 响应内容是预定义的，不是基于实际的语言模型生成的
- 仅用于开发和测试目的，不要在生产环境中使用
- 流式响应使用Server-Sent Events (SSE) 协议，与OpenAI API保持一致