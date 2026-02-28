import pytest
from json_schema_enforcer_proxy.utils import extract_json_from_text

def test_extract_json_from_markdown():
    text = '```json\n{"name": "test"}\n```'
    result = extract_json_from_text(text)
    assert result == '{"name": "test"}'

def test_extract_json_plain():
    text = '{"name": "test"}'
    result = extract_json_from_text(text)
    assert result == '{"name": "test"}'
