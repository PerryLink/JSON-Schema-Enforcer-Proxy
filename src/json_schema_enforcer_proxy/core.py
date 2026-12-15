from dataclasses import dataclass
from typing import Type, Optional, Any
from pydantic import BaseModel
from .ai_client import AIClient
from .utils import extract_json_from_text

@dataclass
class ValidationResult:
    success: bool
    data: Optional[dict]
    attempts: int
    error: Optional[str] = None

class SchemaEnforcer:
    def __init__(self, ai_client: AIClient, max_retries: int = 3):
        self.ai_client = ai_client
        self.max_retries = max_retries

    def enforce(self, schema: Type[BaseModel], prompt: str) -> ValidationResult:
        original_prompt = prompt

        for attempt in range(1, self.max_retries + 1):
            # 先处理 AI 调用本身：网络/API 错误时不能拿未绑定的 json_str 去构造修复 prompt
            try:
                raw_response = self.ai_client.generate(prompt)
            except Exception as e:
                if attempt >= self.max_retries:
                    return ValidationResult(
                        success=False,
                        data=None,
                        attempts=attempt,
                        error=f"AI 调用失败: {e}"
                    )
                # 这次没有拿到模型输出，继续用原始 prompt 重试
                continue

            # 再处理响应解析与 schema 校验
            json_str = ""
            try:
                json_str = extract_json_from_text(raw_response)
                validated = schema.model_validate_json(json_str)
                return ValidationResult(
                    success=True,
                    data=validated.model_dump(),
                    attempts=attempt
                )
            except Exception as e:
                if attempt >= self.max_retries:
                    return ValidationResult(
                        success=False,
                        data=None,
                        attempts=attempt,
                        error=str(e)
                    )

                prompt = self._build_retry_prompt(
                    original_prompt, json_str or repr(raw_response), e, attempt
                )

        return ValidationResult(
            success=False,
            data=None,
            attempts=0,
            error="max_retries 必须大于 0"
        )

    def _build_retry_prompt(self, original: str, failed_json: str, error: Exception, attempt: int) -> str:
        return f"""你之前的 JSON 响应存在验证错误。

原始请求：{original}

你之前的尝试（无效）：
{failed_json}

验证错误：
{str(error)}

请提供修正后的 JSON 响应，要求：
1. 修复上述所有验证错误
2. 严格遵循 schema 要求
3. 只返回有效的 JSON（不要 markdown 代码块，不要解释文字）

这是第 {attempt + 1}/{self.max_retries} 次尝试。"""
