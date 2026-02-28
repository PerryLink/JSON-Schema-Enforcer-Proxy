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
