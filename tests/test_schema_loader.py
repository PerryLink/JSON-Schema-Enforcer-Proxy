import pytest
import json
from pathlib import Path
from pydantic import BaseModel
from json_schema_enforcer_proxy.schema_loader import load_schema

def test_load_python_schema():
    schema = load_schema("tests/fixtures/user_schema.py:User")
    assert issubclass(schema, BaseModel)
    assert hasattr(schema, 'model_fields')


def test_load_json_schema_with_array_and_nested_object(tmp_path):
    schema_file = tmp_path / "schema.json"
    schema_file.write_text(json.dumps({
        "type": "object",
        "properties": {
            "tags": {"type": "array", "items": {"type": "string"}},
            "count": {"type": "integer"},
            "address": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        },
        "required": ["tags"],
    }), encoding="utf-8")

    model = load_schema(str(schema_file))
    instance = model.model_validate_json(
        '{"tags": ["a", "b"], "count": 2, "address": {"city": "Paris"}}'
    )
    assert instance.tags == ["a", "b"]
    assert instance.count == 2
    assert instance.address.city == "Paris"


def test_load_json_schema_does_not_keyerror_without_type(tmp_path):
    schema_file = tmp_path / "schema.json"
    schema_file.write_text(json.dumps({
        "type": "object",
        "properties": {
            "anything": {},
            "maybe": {"type": ["string", "null"]},
            "kind": {"enum": ["a", "b"]},
        },
    }), encoding="utf-8")

    model = load_schema(str(schema_file))
    instance = model.model_validate_json(
        '{"anything": {"nested": true}, "maybe": null, "kind": "a"}'
    )
    assert instance.anything == {"nested": True}
    assert instance.maybe is None
    assert instance.kind == "a"


def test_load_json_schema_rejects_unsupported_ref(tmp_path):
    schema_file = tmp_path / "schema.json"
    schema_file.write_text(json.dumps({
        "type": "object",
        "properties": {"child": {"$ref": "#/$defs/Child"}},
    }), encoding="utf-8")

    with pytest.raises(ValueError, match=r"\$ref"):
        load_schema(str(schema_file))
