# JSON Schema Enforcer Proxy 实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**目标:** 构建一个自动修复 AI 生成 JSON 格式错误的代理，使用 Pydantic 验证 + AI 重试循环

**架构:** 核心由 SchemaEnforcer 协调 AI 客户端和重试逻辑，支持 Python/JSON Schema 加载，通过 Rich 展示修复过程，提供 CLI 和 Python API 两种接口

**技术栈:** Python 3.9+, Pydantic 2.6, Typer 0.12, Rich 13.7, OpenAI SDK 1.12

---

## Task 1: 项目基础设置

**文件:**
- Create: `D:\100project\138-json-schema-enforcer-proxy\pyproject.toml`
- Create: `D:\100project\138-json-schema-enforcer-proxy\.gitignore`
- Create: `D:\100project\138-json-schema-enforcer-proxy\README.md`

**Step 1: 创建 pyproject.toml**

```toml
[tool.poetry]
name = "json-schema-enforcer-proxy"
version = "0.1.0"
description = "自动修复 AI 生成的 JSON 格式错误"
authors = ["Your Name <your.email@example.com>"]
readme = "README.md"
packages = [{include = "json_schema_enforcer_proxy", from = "src"}]

[tool.poetry.dependencies]
python = "^3.9"
pydantic = "^2.6"
typer = "^0.12"
rich = "^13.7"
openai = "^1.12"
python-dotenv = "^1.0"

[tool.poetry.group.dev.dependencies]
pytest = "^8.0"
pytest-cov = "^4.1"
black = "^24.0"
ruff = "^0.2"
mypy = "^1.8"

[tool.poetry.scripts]
json-schema-enforcer-proxy = "json_schema_enforcer_proxy.cli:app"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

**Step 2: 创建 .gitignore**

```
__pycache__/
*.py[cod]
*$py.class
.pytest_cache/
.coverage
htmlcov/
dist/
build/
*.egg-info/
.env
.venv/
venv/
*.log
.mypy_cache/
.ruff_cache/
```

**Step 3: 创建 README.md**

```markdown
# JSON Schema Enforcer Proxy

自动修复 AI 生成的 JSON 格式错误的代理工具。

## 安装

\`\`\`bash
pip install json-schema-enforcer-proxy
\`\`\`

## 快速开始

\`\`\`bash
json-schema-enforcer-proxy enforce --schema user.py:User --prompt "生成用户数据"
\`\`\`
```

**Step 4: 提交**

```bash
git init
git add pyproject.toml .gitignore README.md
git commit -m "chore: 初始化项目结构"
```

---

## Task 2: 工具函数模块 (utils.py)

**文件:**
- Create: `src/json_schema_enforcer_proxy/__init__.py`
- Create: `src/json_schema_enforcer_proxy/utils.py`
- Create: `tests/test_utils.py`

**Step 1: 创建包初始化文件**

```python
"""JSON Schema Enforcer Proxy - 自动修复 AI 生成的 JSON 格式错误"""

__version__ = "0.1.0"
```

**Step 2: 编写 JSON 提取测试**

```python
import pytest
from json_schema_enforcer_proxy.utils import extract_json_from_text

def test_extract_json_from_markdown():
    text = '```json\n{"name": "test"}\n```'
    result = extract_json_from_text(text)
    assert result == '{"name": "test"}'

def test_extract_json_plain():
    text = '{"name": "test"}'
    result = extract_json_from_text(text)
    assert result == '{"name": "test"}'
```

**Step 3: 运行测试验证失败**

运行: `pytest tests/test_utils.py -v`
预期: FAIL - 模块不存在

**Step 4: 实现 JSON 提取函数**

```python
import re
import json
from typing import Optional

def extract_json_from_text(text: str) -> str:
    """从文本中提取 JSON，处理 markdown 代码块"""
    # 移除 markdown 代码块
    json_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', text, re.DOTALL)
    if json_match:
        return json_match.group(1).strip()
    return text.strip()

def parse_json_safe(text: str) -> Optional[dict]:
    """容错 JSON 解析"""
    try:
        json_str = extract_json_from_text(text)
        return json.loads(json_str)
    except json.JSONDecodeError:
        return None
```

**Step 5: 运行测试验证通过**

运行: `pytest tests/test_utils.py -v`
预期: PASS

**Step 6: 提交**

```bash
git add src/json_schema_enforcer_proxy/__init__.py src/json_schema_enforcer_proxy/utils.py tests/test_utils.py
git commit -m "feat: 添加 JSON 提取和解析工具函数"
```

---

## Task 3: AI 客户端模块 (ai_client.py)

**文件:**
- Create: `src/json_schema_enforcer_proxy/ai_client.py`
- Create: `tests/test_ai_client.py`

**Step 1: 编写 AI 客户端测试**

```python
import pytest
from unittest.mock import Mock, patch
from json_schema_enforcer_proxy.ai_client import AIClient

def test_ai_client_generate():
    with patch('json_schema_enforcer_proxy.ai_client.OpenAI') as mock_openai:
        mock_client = Mock()
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content='{"test": "data"}'))]
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client

        client = AIClient(api_key="test", base_url="http://test", model="gpt-4")
        result = client.generate("test prompt")

        assert result == '{"test": "data"}'
```

**Step 2: 运行测试验证失败**

运行: `pytest tests/test_ai_client.py -v`
预期: FAIL - 模块不存在

**Step 3: 实现 AI 客户端**

```python
from openai import OpenAI
from typing import Optional

class AIClient:
    def __init__(self, api_key: str, base_url: str, model: str):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    def generate(self, prompt: str, system_message: Optional[str] = None) -> str:
        messages = []
        if system_message:
            messages.append({"role": "system", "content": system_message})
        messages.append({"role": "user", "content": prompt})

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.7
        )

        return response.choices[0].message.content
```

**Step 4: 运行测试验证通过**

运行: `pytest tests/test_ai_client.py -v`
预期: PASS

**Step 5: 提交**

```bash
git add src/json_schema_enforcer_proxy/ai_client.py tests/test_ai_client.py
git commit -m "feat: 添加 OpenAI 兼容 AI 客户端"
```

---

## Task 4: Schema 加载器模块 (schema_loader.py)

**文件:**
- Create: `src/json_schema_enforcer_proxy/schema_loader.py`
- Create: `tests/test_schema_loader.py`
- Create: `tests/fixtures/user_schema.py`

**Step 1: 创建测试 Schema 文件**

```python
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int
```

**Step 2: 编写 Schema 加载测试**

```python
import pytest
from pydantic import BaseModel
from json_schema_enforcer_proxy.schema_loader import load_schema

def test_load_python_schema():
    schema = load_schema("tests/fixtures/user_schema.py:User")
    assert issubclass(schema, BaseModel)
    assert hasattr(schema, 'model_fields')
```

**Step 3: 运行测试验证失败**

运行: `pytest tests/test_schema_loader.py -v`
预期: FAIL - 模块不存在

**Step 4: 实现 Schema 加载器**

```python
import importlib.util
import sys
from pathlib import Path
from typing import Type
from pydantic import BaseModel, create_model
import json

def load_schema(schema_path: str) -> Type[BaseModel]:
    if ':' in schema_path and schema_path.endswith('.py'):
        return load_python_schema(schema_path)
    elif schema_path.endswith('.json'):
        return load_json_schema(schema_path)
    else:
        raise ValueError(f"不支持的 schema 格式: {schema_path}")

def load_python_schema(schema_path: str) -> Type[BaseModel]:
    file_path, class_name = schema_path.rsplit(':', 1)

    spec = importlib.util.spec_from_file_location("schema_module", file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["schema_module"] = module
    spec.loader.exec_module(module)

    schema_class = getattr(module, class_name)
    if not issubclass(schema_class, BaseModel):
        raise ValueError(f"{class_name} 不是 Pydantic BaseModel")

    return schema_class

def load_json_schema(schema_path: str) -> Type[BaseModel]:
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_dict = json.load(f)

    # 简化实现：仅支持基本类型
    fields = {}
    for prop_name, prop_def in schema_dict.get('properties', {}).items():
        python_type = {
            'string': str,
            'integer': int,
            'number': float,
            'boolean': bool
        }.get(prop_def['type'], str)

        is_required = prop_name in schema_dict.get('required', [])
        fields[prop_name] = (python_type, ... if is_required else None)

    return create_model('DynamicModel', **fields)
```

**Step 5: 运行测试验证通过**

运行: `pytest tests/test_schema_loader.py -v`
预期: PASS

**Step 6: 提交**

```bash
git add src/json_schema_enforcer_proxy/schema_loader.py tests/test_schema_loader.py tests/fixtures/
git commit -m "feat: 添加 Python 和 JSON Schema 加载器"
```

---

## Task 5: 核心业务逻辑 (core.py)

**文件:**
- Create: `src/json_schema_enforcer_proxy/core.py`
- Create: `tests/test_core.py`

**Step 1: 编写核心逻辑测试**

```python
import pytest
from unittest.mock import Mock
from pydantic import BaseModel, ValidationError
from json_schema_enforcer_proxy.core import SchemaEnforcer, ValidationResult

class TestModel(BaseModel):
    name: str
    age: int

def test_schema_enforcer_success_first_try():
    mock_client = Mock()
    mock_client.generate.return_value = '{"name": "John", "age": 30}'

    enforcer = SchemaEnforcer(ai_client=mock_client)
    result = enforcer.enforce(schema=TestModel, prompt="生成用户")

    assert result.success is True
    assert result.data == {"name": "John", "age": 30}
    assert result.attempts == 1
```

**Step 2: 运行测试验证失败**

运行: `pytest tests/test_core.py -v`
预期: FAIL - 模块不存在

**Step 3: 实现核心逻辑**

```python
from dataclasses import dataclass
from typing import Type, Optional, Any
from pydantic import BaseModel, ValidationError
from .ai_client import AIClient
from .utils import extract_json_from_text

@dataclass
class ValidationResult:
    success: bool
    data: Optional[dict]
    attempts: int
    error: Optional[str] = None

class SchemaEnforcer:
    def __init__(self, ai_client: AIClient, max_retries: int = 3):
        self.ai_client = ai_client
        self.max_retries = max_retries

    def enforce(self, schema: Type[BaseModel], prompt: str) -> ValidationResult:
        original_prompt = prompt

        for attempt in range(1, self.max_retries + 1):
            try:
                json_str = self.ai_client.generate(prompt)
                json_str = extract_json_from_text(json_str)

                validated = schema.model_validate_json(json_str)
                return ValidationResult(
                    success=True,
                    data=validated.model_dump(),
                    attempts=attempt
                )
            except (ValidationError, Exception) as e:
                if attempt >= self.max_retries:
                    return ValidationResult(
                        success=False,
                        data=None,
                        attempts=attempt,
                        error=str(e)
                    )

                prompt = self._build_retry_prompt(original_prompt, json_str, e, attempt)

    def _build_retry_prompt(self, original: str, failed_json: str, error: Exception, attempt: int) -> str:
        return f"""你之前的 JSON 响应存在验证错误。

原始请求：{original}

你之前的尝试（无效）：
{failed_json}

验证错误：
{str(error)}

请提供修正后的 JSON 响应，要求：
1. 修复上述所有验证错误
2. 严格遵循 schema 要求
3. 只返回有效的 JSON（不要 markdown 代码块，不要解释文字）

这是第 {attempt + 1}/{self.max_retries} 次尝试。"""
```

**Step 4: 运行测试验证通过**

运行: `pytest tests/test_core.py -v`
预期: PASS

**Step 5: 提交**

```bash
git add src/json_schema_enforcer_proxy/core.py tests/test_core.py
git commit -m "feat: 添加核心 SchemaEnforcer 和重试逻辑"
```

---

## Task 6: CLI 接口 (cli.py)

**文件:**
- Create: `src/json_schema_enforcer_proxy/cli.py`
- Create: `src/json_schema_enforcer_proxy/__main__.py`
- Create: `tests/test_cli.py`

**Step 1: 编写 CLI 测试**

```python
import pytest
from typer.testing import CliRunner
from json_schema_enforcer_proxy.cli import app

runner = CliRunner()

def test_cli_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "json-schema-enforcer-proxy" in result.stdout
```

**Step 2: 运行测试验证失败**

运行: `pytest tests/test_cli.py -v`
预期: FAIL - 模块不存在

**Step 3: 实现 CLI 接口**

```python
import typer
import os
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from .core import SchemaEnforcer
from .ai_client import AIClient
from .schema_loader import load_schema

app = typer.Typer(help="JSON Schema Enforcer Proxy - 自动修复 AI 生成的 JSON 格式错误")
console = Console()

@app.command()
def enforce(
    schema: str = typer.Option(..., help="Schema 路径 (例: user.py:User 或 schema.json)"),
    prompt: str = typer.Option(..., help="提示词"),
    api_key: Optional[str] = typer.Option(None, envvar="OPENAI_API_KEY", help="API Key"),
    base_url: str = typer.Option("https://api.openai.com/v1", envvar="OPENAI_BASE_URL", help="API Base URL"),
    model: str = typer.Option("gpt-4", envvar="OPENAI_MODEL", help="模型名称"),
    max_retries: int = typer.Option(3, help="最大重试次数"),
    output: Optional[Path] = typer.Option(None, help="输出文件路径")
):
    """执行 JSON Schema 强制验证"""
    if not api_key:
        console.print("[red]错误: 需要提供 API Key[/red]")
        raise typer.Exit(1)

    try:
        schema_class = load_schema(schema)
        ai_client = AIClient(api_key=api_key, base_url=base_url, model=model)
        enforcer = SchemaEnforcer(ai_client=ai_client, max_retries=max_retries)

        console.print(Panel(f"⚡ 调用 AI API...", title=f"尝试 1"))
        result = enforcer.enforce(schema=schema_class, prompt=prompt)

        if result.success:
            console.print(Panel(
                f"✅ 经过 {result.attempts} 次尝试生成有效 JSON\n\n{result.data}",
                title="成功"
            ))

            if output:
                import json
                output.write_text(json.dumps(result.data, indent=2, ensure_ascii=False))
                console.print(f"[green]已保存到 {output}[/green]")
        else:
            console.print(Panel(f"❌ 验证失败: {result.error}", title="失败"))
            raise typer.Exit(1)

    except Exception as e:
        console.print(f"[red]错误: {e}[/red]")
        raise typer.Exit(1)

if __name__ == "__main__":
    app()
```

**Step 4: 创建入口点**

```python
from .cli import app

if __name__ == "__main__":
    app()
```

**Step 5: 运行测试验证通过**

运行: `pytest tests/test_cli.py -v`
预期: PASS

**Step 6: 提交**

```bash
git add src/json_schema_enforcer_proxy/cli.py src/json_schema_enforcer_proxy/__main__.py tests/test_cli.py
git commit -m "feat: 添加 Typer CLI 接口"
```

---

## Task 7: 更新包导出

**文件:**
- Modify: `src/json_schema_enforcer_proxy/__init__.py`

**Step 1: 更新 __init__.py**

```python
"""JSON Schema Enforcer Proxy - 自动修复 AI 生成的 JSON 格式错误"""

__version__ = "0.1.0"

from .core import SchemaEnforcer, ValidationResult
from .ai_client import AIClient
from .schema_loader import load_schema

__all__ = [
    "SchemaEnforcer",
    "ValidationResult",
    "AIClient",
    "load_schema",
]
```

**Step 2: 提交**

```bash
git add src/json_schema_enforcer_proxy/__init__.py
git commit -m "feat: 更新包导出接口"
```

---

## Task 8: 添加配置文件支持

**文件:**
- Create: `tests/conftest.py`

**Step 1: 创建 pytest 配置**

```python
import pytest
from pathlib import Path

@pytest.fixture
def test_data_dir():
    return Path(__file__).parent / "fixtures"
```

**Step 2: 提交**

```bash
git add tests/conftest.py
git commit -m "test: 添加 pytest 配置文件"
```

---

## 验证和完成

**Step 1: 运行所有测试**

运行: `pytest tests/ -v --cov=src/json_schema_enforcer_proxy`
预期: 所有测试通过，覆盖率 > 80%

**Step 2: 代码质量检查**

运行: `ruff check src/ tests/`
预期: 无错误

**Step 3: 类型检查**

运行: `mypy src/`
预期: 无类型错误

**Step 4: 最终提交**

```bash
git add .
git commit -m "chore: 完成 MVP 实现"
```

---

## 后续步骤

1. 编写使用文档和示例
2. 添加更多测试用例（边界情况、错误处理）
3. 优化 Rich 终端输出（进度条、彩色面板）
4. 添加交互式模式
5. 发布到 PyPI
