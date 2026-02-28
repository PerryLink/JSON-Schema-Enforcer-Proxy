import importlib.util
import sys
from pathlib import Path
from typing import Type
from pydantic import BaseModel, create_model
import json

def load_schema(schema_path: str) -> Type[BaseModel]:
    if ':' in schema_path and '.py' in schema_path:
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
