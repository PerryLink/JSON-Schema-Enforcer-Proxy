import re
import json
from typing import Optional

def extract_json_from_text(text: str) -> str:
    """从文本中提取 JSON，处理 markdown 代码块"""
    json_match = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', text, re.DOTALL)
    if json_match:
        return json_match.group(1).strip()
    return text.strip()

def parse_json_safe(text: str) -> Optional[dict]:
    """容错 JSON 解析"""
    try:
        json_str = extract_json_from_text(text)
        return json.loads(json_str)
    except json.JSONDecodeError:
        return None
