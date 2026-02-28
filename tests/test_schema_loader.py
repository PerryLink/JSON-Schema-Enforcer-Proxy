import pytest
from pydantic import BaseModel
from json_schema_enforcer_proxy.schema_loader import load_schema

def test_load_python_schema():
    schema = load_schema("tests/fixtures/user_schema.py:User")
    assert issubclass(schema, BaseModel)
    assert hasattr(schema, 'model_fields')
