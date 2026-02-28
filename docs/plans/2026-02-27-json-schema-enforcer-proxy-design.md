# JSON Schema Enforcer Proxy - 设计文档

**日期**: 2026-02-27
**状态**: 已批准
**作者**: Claude Opus 4.6

---

## 1. 项目概述

### 核心问题
在使用 AI API（如 OpenAI、Claude 等）生成 JSON 数据时，经常遇到格式错误：
- 缺少括号或逗号
- 使用单引号而非双引号
- 包含 markdown 代码块包装
- 字段类型不匹配

这些错误导致 JSON 解析失败，程序崩溃。

### 解决方案
创建一个自动修复代理，使用 **Pydantic 验证 + AI 重试循环**：
1. AI 生成 JSON → Pydantic 验证
2. 验证失败 → 捕获详细错误信息
3. 将错误反馈给 AI → AI 重新生成
4. 重复直到成功或达到最大重试次数（默认 3 次）

### 视觉特色
使用 Rich 库展示修复过程：`Error ❌` → `Auto-Fixing 🔄` → `Success ✅`

---

## 2. 架构设计

### 核心流程

```
用户输入 → CLI 解析 → Schema 加载 → AI 生成 JSON → Pydantic 验证
                                         ↓              ↓
                                    [返回结果]    [验证失败?]
                                                       ↓
                                              重试循环（最多3次）
                                                       ↓
                                              错误反馈 → AI 重新生成
```

### 模块划分

- **`cli.py`** - Typer CLI 接口
  - 支持直接命令模式（用于脚本集成）
  - 支持交互式模式（用于探索和测试）

- **`core.py`** - 核心业务逻辑
  - `SchemaEnforcer` 类：主要协调器
  - `RetryLoop` 类：重试逻辑管理
  - `ValidationResult` 数据类：封装验证结果

- **`schema_loader.py`** - Schema 加载器
  - 自动检测文件类型（.py 或 .json）
  - 加载 Python 类定义（Pydantic 模型）
  - 加载 JSON Schema 文件并动态创建 Pydantic 模型

- **`ai_client.py`** - AI 客户端
  - 基于 OpenAI SDK 的兼容接口客户端
  - 支持自定义 base_url（支持多种 AI 提供商）

- **`utils.py`** - 工具函数
  - JSON 解析辅助函数（容错解析）
  - 从文本中提取 JSON（处理 markdown 代码块）
  - Rich 格式化辅助函数
  - 错误消息美化

---

## 3. 技术实现细节

### 3.1 Schema 加载策略

**自动检测逻辑**：
```python
def load_schema(schema_path: str) -> Type[BaseModel]:
    if schema_path.endswith('.py'):
        # 格式：path/to/file.py:ClassName
        return load_python_schema(schema_path)
    elif schema_path.endswith('.json'):
        # 动态创建 Pydantic 模型
        return load_json_schema(schema_path)
    else:
        raise ValueError("不支持的 schema 格式")
```

**支持的输入方式**：

1. **Python 类定义**：
```python
# user_schema.py
from pydantic import BaseModel, EmailStr

class User(BaseModel):
    name: str
    age: int
    email: EmailStr
```

2. **JSON Schema 文件**：
```json
{
  "type": "object",
  "properties": {
    "name": {"type": "string"},
    "age": {"type": "integer"},
    "email": {"type": "string", "format": "email"}
  },
  "required": ["name", "age", "email"]
}
```

### 3.2 AI 客户端设计

**OpenAI 兼容接口**：
```python
from openai import OpenAI

class AIClient:
    def __init__(self, api_key: str, base_url: str, model: str):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model

    def generate(self, prompt: str, system_message: str = None) -> str:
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

**支持的提供商**：
- OpenAI: `https://api.openai.com/v1`
- Azure OpenAI: `https://<resource>.openai.azure.com/`
- Ollama: `http://localhost:11434/v1`
- 其他兼容 OpenAI API 的服务

### 3.3 重试循环设计

**重试策略**：
```python
class RetryLoop:
    def __init__(self, max_attempts: int = 3):
        self.max_attempts = max_attempts
        self.current_attempt = 0

    def execute(self, prompt: str, schema: Type[BaseModel]) -> dict:
        while self.current_attempt < self.max_attempts:
            self.current_attempt += 1

            # 调用 AI 生成 JSON
            json_str = self.ai_client.generate(prompt)

            # 尝试验证
            try:
                data = schema.model_validate_json(json_str)
                return data.model_dump()  # 成功
            except ValidationError as e:
                if self.current_attempt >= self.max_attempts:
                    raise  # 重试耗尽

                # 构建错误反馈提示词
                prompt = self.build_retry_prompt(
                    original_prompt=prompt,
                    failed_json=json_str,
                    error=e,
                    attempt=self.current_attempt
                )
```

**错误反馈提示词模板**：
```
你之前的 JSON 响应存在验证错误。

原始请求：{original_prompt}

你之前的尝试（无效）：
{failed_json}

验证错误：
• 缺少必需字段 'name'
• 'age' 类型无效（期望 int，实际 str）

请提供修正后的 JSON 响应，要求：
1. 修复上述所有验证错误
2. 严格遵循 schema 要求
3. 只返回有效的 JSON（不要 markdown 代码块，不要解释文字）

这是第 {attempt}/{max_attempts} 次尝试。
```

### 3.4 视觉反馈设计

**使用 Rich 库展示修复过程**：

```
┌─ 尝试 1 ────────────────────────────────────┐
│ ⚡ 调用 AI API...                           │
└────────────────────────────────────────────┘

┌─ 验证失败 ──────────────────────────────────┐
│ ❌ 缺少必需字段 'name'                      │
│ ❌ 'age' 类型无效（期望 int）               │
└────────────────────────────────────────────┘

┌─ 自动修复中 (尝试 2/3) ─────────────────────┐
│ 🔄 将错误反馈发送给 AI...                  │
└────────────────────────────────────────────┘

┌─ 成功 ──────────────────────────────────────┐
│ ✅ 经过 2 次尝试生成有效 JSON               │
│                                              │
│ {                                            │
│   "name": "John Doe",                       │
│   "age": 30                                 │
│ }                                            │
└────────────────────────────────────────────┘
```

---

## 4. 用户体验设计

### 4.1 CLI 接口

**直接命令模式**：
```bash
json-schema-enforcer-proxy enforce \
  --schema user_schema.py:User \
  --prompt "生成一个用户资料：John Doe，30岁" \
  --api-key sk-xxx \
  --base-url https://api.openai.com/v1 \
  --model gpt-4 \
  --max-retries 3 \
  --output result.json
```

**交互式模式**：
```bash
json-schema-enforcer-proxy interactive

? Schema 文件路径: user_schema.py:User
? 提示词: 生成一个用户资料：John Doe，30岁
? API Key: sk-xxx
? Base URL [https://api.openai.com/v1]:
? 模型 [gpt-4]:
? 最大重试次数 [3]:
```

**环境变量支持**：
```bash
export OPENAI_API_KEY=sk-xxx
export OPENAI_BASE_URL=https://api.openai.com/v1
export OPENAI_MODEL=gpt-4

json-schema-enforcer-proxy enforce \
  --schema user_schema.py:User \
  --prompt "生成一个用户资料：John Doe，30岁"
```

### 4.2 Python API

```python
from json_schema_enforcer_proxy import SchemaEnforcer
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int
    email: str

enforcer = SchemaEnforcer(
    api_key="sk-xxx",
    base_url="https://api.openai.com/v1",
    model="gpt-4"
)

result = enforcer.enforce(
    schema=User,
    prompt="生成一个用户资料：John Doe"
)

if result.success:
    user = User(**result.data)
    print(user)
```

---

## 5. 项目结构

```
json-schema-enforcer-proxy/
├── src/
│   └── json_schema_enforcer_proxy/
│       ├── __init__.py           # 包初始化
│       ├── __main__.py           # 入口点
│       ├── cli.py                # Typer CLI 接口
│       ├── core.py               # SchemaEnforcer + RetryLoop
│       ├── schema_loader.py      # Python/JSON Schema 加载
│       ├── ai_client.py          # OpenAI 兼容客户端
│       └── utils.py              # JSON 解析 + Rich UI
├── tests/
│   ├── conftest.py               # Pytest 配置
│   ├── test_cli.py
│   ├── test_core.py
│   ├── test_schema_loader.py
│   ├── test_ai_client.py
│   └── test_utils.py
├── docs/
│   └── plans/
│       └── 2026-02-27-json-schema-enforcer-proxy-design.md
├── .gitignore
├── LICENSE
├── README.md
├── pyproject.toml                # Poetry 配置
└── poetry.lock
```

---

## 6. 技术栈

### 核心依赖

```toml
[tool.poetry.dependencies]
python = "^3.9"
pydantic = "^2.6"           # JSON 验证
typer = "^0.12"             # CLI 框架
rich = "^13.7"              # 终端 UI
openai = "^1.12"            # AI 客户端
python-dotenv = "^1.0"      # 环境变量管理
```

### 开发依赖

```toml
[tool.poetry.group.dev.dependencies]
pytest = "^8.0"             # 测试框架
pytest-cov = "^4.1"         # 测试覆盖率
black = "^24.0"             # 代码格式化
ruff = "^0.2"               # 代码检查
mypy = "^1.8"               # 类型检查
```

---

## 7. MVP 功能范围

### 必须实现（MVP）

1. ✅ **Schema 加载**
   - 支持 Python 类定义（.py 文件）
   - 支持 JSON Schema 文件（.json 文件）
   - 自动检测文件类型

2. ✅ **CLI 接口**
   - 直接命令模式（用于脚本集成）
   - 交互式模式（用于探索和测试）
   - 环境变量支持

3. ✅ **AI 集成**
   - OpenAI 兼容接口客户端
   - 支持自定义 base_url（支持多种模型）
   - 支持自定义 model 参数

4. ✅ **重试循环**
   - 自动重试（最多 3 次）
   - 详细的错误反馈
   - 错误上下文构建

5. ✅ **视觉反馈**
   - Rich 终端输出
   - 进度指示器
   - 错误和成功面板

6. ✅ **Python API**
   - 可编程接口
   - 类型安全
   - 易于集成

### 暂不实现（后续版本）

- 配置文件持久化（.json-schema-enforcer.yaml）
- 批量处理（一次处理多个 JSON）
- Web UI（基于 FastAPI）
- 更多 AI 提供商的专用适配器
- Schema 自动推断
- 性能分析和优化建议

---

## 8. 测试策略

### 端到端测试
1. 使用 mock AI 提供商测试完整流程
2. 测试第 1 次尝试成功的场景
3. 测试第 2-3 次尝试成功的场景
4. 测试重试耗尽的场景

### 单元测试
1. JSON 解析工具函数（处理各种格式错误）
2. Pydantic 验证逻辑
3. 重试策略
4. 错误上下文构建

### 集成测试
1. CLI 命令执行
2. Schema 加载（Python 类和 JSON Schema）
3. AI 客户端集成

### 测试覆盖率目标
- 核心逻辑：90%+
- 工具函数：80%+
- CLI 接口：70%+

---

## 9. 风险和缓解措施

### 风险 1：AI API 成本
**缓解**：
- 限制最大重试次数（默认 3 次）
- 提供本地模型选项（Ollama）
- 清晰的成本警告

### 风险 2：复杂 Schema 验证失败
**缓解**：
- 提供详细的错误上下文
- 支持自定义提示词模板
- 允许用户调整重试策略

### 风险 3：不同 AI 模型表现差异
**缓解**：
- 支持多个提供商（通过 base_url 配置）
- 允许用户选择模型
- 提供最佳实践文档

### 风险 4：网络超时和 API 限流
**缓解**：
- 可配置的超时设置
- 友好的错误消息
- 重试间隔建议

---

## 10. 成功指标

1. **功能完整性**
   - 支持 Python 类和 JSON Schema 两种输入
   - 支持直接命令和交互式两种模式
   - OpenAI 兼容接口（支持多种模型）
   - 重试成功率 > 80%（对于可修复的错误）

2. **代码质量**
   - 测试覆盖率 > 80%
   - 类型提示覆盖率 100%
   - 通过 black、ruff、mypy 检查

3. **用户体验**
   - 清晰的错误消息
   - 美观的终端输出
   - 详细的文档和示例

4. **性能**
   - 单次验证 < 5 秒（不含 AI API 调用）
   - 内存占用 < 100MB

---

## 11. 下一步

1. ✅ 设计文档已批准
2. 🔄 调用 `writing-plans` skill 创建实现计划
3. ⏳ 执行实现计划
4. ⏳ 编写测试
5. ⏳ 编写文档
6. ⏳ 发布到 PyPI

---

**设计批准日期**: 2026-02-27
**批准人**: 用户
**下一步**: 调用 `writing-plans` skill 创建实现计划
