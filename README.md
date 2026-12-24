<!-- perrylink-dsh-ported-banner -->
> **Status: Reference Archive — Active development moved to `PerryLink/dsh-translate`.**
> 核心能力已迁入 `dsh-translate` 持续演进，本仓作为独立 Python 参考实现归档保存。

<div align="center">

# JSON-Schema-Enforcer-Proxy
[![Gitee](https://img.shields.io/badge/Gitee-mirror-c71d23?logo=gitee)](https://gitee.com/perrylink/json-schema-enforcer-proxy)

**Automatically validate and repair AI-generated JSON against a schema for reliable structured output.**

*Ported into [dsh-translate](https://github.com/PerryLink/dsh-translate) — part of the PerryLink DSH Plugin Family.*

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

[English](README.md) · [简体中文](README.zh.md)

</div>

---

## What it does

JSON-Schema-Enforcer-Proxy prompts a language model to produce structured data, validates the response against a schema, and retries on failure until the output is valid. Schemas can be defined as Pydantic models or standard JSON Schema files.

## Features

- **Automatic validation & repair** — validates each response against a JSON schema and automatically retries on failure
- **Pydantic integration** — supports both Pydantic models and standard JSON schemas
- **Flexible schema loading** — load schemas from Python classes or JSON files
- **Configurable retries** — set the maximum number of validation attempts
- **Rich CLI interface** — terminal output with progress indicators

## Quick start

```bash
pip install "git+https://github.com/PerryLink/JSON-Schema-Enforcer-Proxy.git"
# (installs from source; not yet on PyPI)
```

### Basic usage

```bash
# Using a Pydantic model
json-schema-enforcer-proxy enforce \
  --schema user.py:User \
  --prompt "Generate user data with name and email" \
  --api-key YOUR_API_KEY

# Using a JSON Schema file
json-schema-enforcer-proxy enforce \
  --schema schema.json \
  --prompt "Generate product information" \
  --api-key YOUR_API_KEY

# Save output to a file
json-schema-enforcer-proxy enforce \
  --schema user.py:User \
  --prompt "Generate user data" \
  --output result.json
```

### Environment variables

```bash
export OPENAI_API_KEY="your-api-key"
export OPENAI_BASE_URL="https://api.openai.com/v1"  # Optional
export OPENAI_MODEL="gpt-4"  # Optional
```

## Usage

### Defining schemas

**Using Pydantic:**

```python
from pydantic import BaseModel, EmailStr

class User(BaseModel):
    name: str
    email: EmailStr
    age: int
```

**Using JSON Schema:**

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

### CLI options

- `--schema` — schema path (e.g., `user.py:User` or `schema.json`)
- `--prompt` — prompt for AI generation
- `--api-key` — OpenAI API key (or set `OPENAI_API_KEY`)
- `--base-url` — API base URL (default: OpenAI)
- `--model` — model name (default: `gpt-4`)
- `--max-retries` — maximum retry attempts (default: `3`)
- `--output` — output file path

### Python API

```python
from json_schema_enforcer_proxy import SchemaEnforcer, AIClient, load_schema

schema = load_schema("user.py:User")   # or "schema.json"
client = AIClient(api_key="...", base_url="https://api.openai.com/v1", model="gpt-4")
enforcer = SchemaEnforcer(ai_client=client, max_retries=3)

result = enforcer.enforce(schema=schema, prompt="Generate user data")
print(result.success, result.attempts, result.data)
```

## Tech stack

- **Python 3.9+** — core language
- **Pydantic 2.6+** — schema validation
- **Typer** — CLI framework
- **Rich** — terminal formatting
- **OpenAI API** — AI model integration

## Development

```bash
poetry install
poetry run pytest
poetry run ruff check .
```

## Related

- [dsh-translate](https://github.com/PerryLink/dsh-translate) — the DSH plugin this project was ported into
- [PerryLink](https://github.com/PerryLink) — the PerryLink DSH plugin family

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

[Apache License 2.0](LICENSE) © 2026 PerryLink
