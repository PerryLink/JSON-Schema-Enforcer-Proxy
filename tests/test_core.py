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


def test_schema_enforcer_ai_exception_does_not_raise_unbound_local_error():
    class Boom:
        def generate(self, prompt):
            raise ConnectionError("api down")

    enforcer = SchemaEnforcer(ai_client=Boom(), max_retries=3)
    result = enforcer.enforce(schema=UserModel, prompt="生成用户")

    assert result.success is False
    assert result.attempts == 3
    assert "api down" in result.error


def test_schema_enforcer_retries_original_prompt_after_ai_error():
    mock_client = Mock()
    mock_client.generate.side_effect = [
        ConnectionError("api down"),
        '{"name": "John", "age": 30}',
    ]

    enforcer = SchemaEnforcer(ai_client=mock_client, max_retries=3)
    result = enforcer.enforce(schema=UserModel, prompt="原始请求")

    assert result.success is True
    assert result.attempts == 2
    assert mock_client.generate.call_args_list[0].args[0] == "原始请求"
    assert mock_client.generate.call_args_list[1].args[0] == "原始请求"


def test_schema_enforcer_retries_validation_errors_with_feedback():
    mock_client = Mock()
    mock_client.generate.side_effect = [
        '{"name": 123, "age": "abc"}',
        '{"name": "John", "age": 30}',
    ]

    enforcer = SchemaEnforcer(ai_client=mock_client, max_retries=3)
    result = enforcer.enforce(schema=UserModel, prompt="生成用户")

    assert result.success is True
    assert result.attempts == 2
    retry_prompt = mock_client.generate.call_args_list[1].args[0]
    assert "验证错误" in retry_prompt
