import importlib.util
import sys
from pathlib import Path
from typing import Any, Literal, Type, Union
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

    if not isinstance(schema_dict, dict):
        raise ValueError("JSON Schema 根节点必须是对象")

    schema_type = schema_dict.get("type")
    if schema_type not in (None, "object"):
        raise ValueError(f"JSON Schema 根节点必须是 object，收到: {schema_type}")

    return _build_object_model("DynamicModel", schema_dict)


_SCALAR_TYPES = {
    "string": str,
    "integer": int,
    "number": float,
    "boolean": bool,
    "null": type(None),
}


def _build_object_model(name: str, schema_def: dict) -> Type[BaseModel]:
    """递归地把 object 类型的 JSON Schema 转成 Pydantic 模型"""
    fields = {}
    properties = schema_def.get("properties", {})
    required = set(schema_def.get("required", []))

    if properties and not isinstance(properties, dict):
        raise ValueError(f"JSON Schema {name}.properties 必须是对象")

    for prop_name, prop_def in properties.items():
        annotation = _annotation_from_schema(prop_def, f"{name}_{prop_name}")
        fields[prop_name] = (annotation, ... if prop_name in required else None)

    return create_model(name, **fields)


def _annotation_from_schema(schema_def: Any, name: str) -> Any:
    """把 JSON Schema 片段转换为可用于 Pydantic 字段的类型注解"""
    if isinstance(schema_def, bool):
        # JSON Schema 允许 true/false 作为子 schema
        return Any
    if not isinstance(schema_def, dict):
        return Any

    if "$ref" in schema_def:
        raise ValueError(f"暂不支持 JSON Schema $ref（字段 {name}）")
    if "allOf" in schema_def:
        raise ValueError(f"暂不支持 JSON Schema allOf（字段 {name}）")

    for union_key in ("anyOf", "oneOf"):
        if union_key in schema_def:
            options = schema_def[union_key]
            if not isinstance(options, list) or not options:
                return Any
            types = tuple(
                _annotation_from_schema(option, name) for option in options
            )
            return types[0] if len(types) == 1 else Union[types]

    if "enum" in schema_def and isinstance(schema_def["enum"], list):
        values = tuple(schema_def["enum"])
        if values:
            return Literal[values]
        return Any

    schema_type = schema_def.get("type")

    if schema_type is None:
        # 标准 JSON Schema 允许省略 type；这里按结构推断，无法推断时用 Any
        if "properties" in schema_def:
            schema_type = "object"
        elif "items" in schema_def:
            schema_type = "array"
        else:
            return Any

    if isinstance(schema_type, list):
        types = tuple(
            _annotation_for_scalar_or_container(item, schema_def, name)
            for item in schema_type
        )
        return types[0] if len(types) == 1 else Union[types]

    return _annotation_for_scalar_or_container(schema_type, schema_def, name)


def _annotation_for_scalar_or_container(schema_type: str, schema_def: dict, name: str) -> Any:
    if schema_type in _SCALAR_TYPES:
        return _SCALAR_TYPES[schema_type]
    if schema_type == "array":
        items = schema_def.get("items")
        if items is None:
            return list
        item_type = _annotation_from_schema(items, f"{name}_item")
        return list[item_type]
    if schema_type == "object":
        if "properties" in schema_def:
            return _build_object_model(name, schema_def)
        # 没有 properties 的 object（例如任意字典）
        return dict
    raise ValueError(f"不支持的 JSON Schema 类型: {schema_type}（字段 {name}）")
