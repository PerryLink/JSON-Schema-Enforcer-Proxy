# JSON Schema Enforcer Proxy

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-Apache%202.0-green.svg)](LICENSE)

**Automatically fix JSON format errors in AI-generated responses**

A proxy tool that validates and repairs AI-generated JSON against predefined schemas, ensuring reliable structured output from language models.

---

**自动修复 AI 生成的 JSON 格式错误**

一个代理工具，用于验证和修复 AI 生成的 JSON，确保其符合预定义的 schema，从而获得可靠的结构化输出。

## ✨ Features / 核心特性

- **Automatic Validation & Repair** - Validates AI responses against JSON schemas and automatically retries on failure / 自动验证和修复 - 根据 JSON schema 验证 AI 响应，失败时自动重试
- **Pydantic Integration** - Supports both Pydantic models and standard JSON schemas / Pydantic 集成 - 支持 Pydantic 模型和标准 JSON schema
- **Flexible Schema Loading** - Load schemas from Python classes or JSON files / 灵活的 Schema 加载 - 从 Python 类或 JSON 文件加载 schema
- **Configurable Retries** - Set maximum retry attempts for validation / 可配置重试 - 设置验证的最大重试次数
- **Rich CLI Interface** - Beautiful terminal output with progress indicators / 丰富的 CLI 界面 - 带进度指示器的美观终端输出

## 🚀 Quick Start / 快速开始

### Installation / 安装

```bash
pip install json-schema-enforcer-proxy
```

### Basic Usage / 基本使用

```bash
# Using Pydantic model / 使用 Pydantic 模型
json-schema-enforcer-proxy enforce \
  --schema user.py:User \
  --prompt "Generate user data with name and email" \
  --api-key YOUR_API_KEY

# Using JSON schema file / 使用 JSON schema 文件
json-schema-enforcer-proxy enforce \
  --schema schema.json \
  --prompt "Generate product information" \
  --api-key YOUR_API_KEY

# Save output to file / 保存输出到文件
json-schema-enforcer-proxy enforce \
  --schema user.py:User \
  --prompt "Generate user data" \
  --output result.json
```

### Environment Variables / 环境变量

```bash
export OPENAI_API_KEY="your-api-key"
export OPENAI_BASE_URL="https://api.openai.com/v1"  # Optional / 可选
export OPENAI_MODEL="gpt-4"  # Optional / 可选
```

## 📖 Usage Guide / 使用指南

### Defining Schemas / 定义 Schema

**Using Pydantic / 使用 Pydantic:**

```python
from pydantic import BaseModel, EmailStr

class User(BaseModel):
    name: str
    email: EmailStr
    age: int
```

**Using JSON Schema / 使用 JSON Schema:**

```json
{
  "type": "object",
  "properties": {
    "name": {"type": "string"},
    "email": {"type": "string", "format": "email"},
    "age": {"type": "integer"}
  },
  "required": ["name", "email", "age"]
}
```

### CLI Options / CLI 选项

- `--schema` - Schema path (e.g., `user.py:User` or `schema.json`) / Schema 路径
- `--prompt` - Prompt for AI generation / AI 生成的提示词
- `--api-key` - OpenAI API key (or set `OPENAI_API_KEY`) / OpenAI API 密钥
- `--base-url` - API base URL (default: OpenAI) / API 基础 URL
- `--model` - Model name (default: `gpt-4`) / 模型名称
- `--max-retries` - Maximum retry attempts (default: 3) / 最大重试次数
- `--output` - Output file path / 输出文件路径

## 📁 Project Structure / 项目结构

```
json-schema-enforcer-proxy/
├── src/
│   └── json_schema_enforcer_proxy/
│       ├── __init__.py          # Package exports / 包导出
│       ├── cli.py               # CLI interface / CLI 接口
│       ├── core.py              # Core validation logic / 核心验证逻辑
│       ├── ai_client.py         # AI API client / AI API 客户端
│       ├── schema_loader.py     # Schema loading utilities / Schema 加载工具
│       └── utils.py             # Helper functions / 辅助函数
├── tests/                       # Test suite / 测试套件
├── pyproject.toml               # Project configuration / 项目配置
├── README.md                    # This file / 本文件
├── LICENSE                      # Apache 2.0 License / Apache 2.0 许可证
└── CONTRIBUTING.md              # Contribution guidelines / 贡献指南
```

## 🛠️ Tech Stack / 技术栈

- **Python 3.9+** - Core language / 核心语言
- **Pydantic 2.6+** - Schema validation / Schema 验证
- **Typer** - CLI framework / CLI 框架
- **Rich** - Terminal formatting / 终端格式化
- **OpenAI API** - AI model integration / AI 模型集成

## 📄 License / 许可证

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

本项目采用 Apache License 2.0 许可证 - 详见 [LICENSE](LICENSE) 文件。

Copyright 2026 Chance Dean (novelnexusai@outlook.com)

## 🤝 Contributing / 贡献

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

欢迎贡献！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解指南。
