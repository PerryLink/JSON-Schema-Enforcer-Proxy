import pytest
from unittest.mock import Mock
from pydantic import BaseModel, ValidationError
from json_schema_enforcer_proxy.core import SchemaEnforcer, ValidationResult

class UserModel(BaseModel):
    name: str
    age: int

def test_schema_enforcer_success_first_try():
    mock_client = Mock()
    mock_client.generate.return_value = '{"name": "John", "age": 30}'

    enforcer = SchemaEnforcer(ai_client=mock_client)
    result = enforcer.enforce(schema=UserModel, prompt="生成用户")

    assert result.success is True
    assert result.data == {"name": "John", "age": 30}
    assert result.attempts == 1
