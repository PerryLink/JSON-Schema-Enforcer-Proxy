<div align="center">

# JSON-Schema-Enforcer-Proxy

**Automatically validate and repair AI-generated JSON against a schema for reliable structured output.**

*Ported into [dsh-translate](https://github.com/PerryLink/dsh-translate) — part of the PerryLink DSH Plugin Family.*

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

[English](README.md) · [简体中文](README.zh.md)

</div>

---

## What it does

JSON-Schema-Enforcer-Proxy prompts a language model to produce structured data, validates the response against a schema, and retries on failure until the output is valid. Schemas can be defined as Pydantic models or standard JSON Schema files.

## Features

- **Automatic validation and repair** — validates each response and retries on failure
- **Pydantic + JSON Schema** — load schemas from a Python class (`user.py:User`) or a JSON file (`schema.json`)
- **Configurable retries** — set the maximum number of attempts
- **Rich CLI** — single `enforce` command with progress output

## Quick start

```bash
pip install json-schema-enforcer-proxy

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

# Save the result to a file
json-schema-enforcer-proxy enforce \
  --schema user.py:User \
  --prompt "Generate user data" \
  --output result.json
```

The API key can also come from `OPENAI_API_KEY`; `OPENAI_BASE_URL` and `OPENAI_MODEL` set the endpoint and model.

## Usage

### Defining schemas

Pydantic model (`user.py`):

```python
from pydantic import BaseModel, EmailStr

class User(BaseModel):
    name: str
    email: EmailStr
    age: int
```

JSON Schema file (`schema.json`):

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

- `--schema` — schema path (`user.py:User` or `schema.json`)
- `--prompt` — prompt for the model
- `--api-key` — OpenAI API key (or set `OPENAI_API_KEY`)
- `--base-url` — API base URL (default `https://api.openai.com/v1`)
- `--model` — model name (default `gpt-4`)
- `--max-retries` — maximum retry attempts (default `3`)
- `--output` — output file path

### Python API

```python
from json_schema_enforcer_proxy import SchemaEnforcer, AIClient, load_schema

schema = load_schema("user.py:User")   # or "schema.json"
client = AIClient(api_key="...", model="gpt-4")
enforcer = SchemaEnforcer(ai_client=client, max_retries=3)

result = enforcer.enforce(schema=schema, prompt="Generate user data")
print(result.success, result.attempts, result.data)
```

## Development

```bash
poetry install
poetry run pytest
poetry run ruff check .
```

## License

[Apache License 2.0](LICENSE) © 2026 PerryLink
