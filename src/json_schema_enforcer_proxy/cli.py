import typer
import os
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from .core import SchemaEnforcer
from .ai_client import AIClient
from .schema_loader import load_schema

app = typer.Typer(help="JSON Schema Enforcer Proxy - 自动修复 AI 生成的 JSON 格式错误")
console = Console()


@app.callback()
def _callback():
    """JSON Schema Enforcer Proxy 命令行工具"""
    pass


@app.command()
def enforce(
    schema: str = typer.Option(..., help="Schema 路径 (例: user.py:User 或 schema.json)"),
    prompt: str = typer.Option(..., help="提示词"),
    api_key: Optional[str] = typer.Option(None, envvar="OPENAI_API_KEY", help="API Key"),
    base_url: str = typer.Option("https://api.openai.com/v1", envvar="OPENAI_BASE_URL", help="API Base URL"),
    model: str = typer.Option("gpt-4", envvar="OPENAI_MODEL", help="模型名称"),
    max_retries: int = typer.Option(3, help="最大重试次数"),
    output: Optional[Path] = typer.Option(None, help="输出文件路径")
):
    """执行 JSON Schema 强制验证"""
    if not api_key:
        console.print("[red]错误: 需要提供 API Key[/red]")
        raise typer.Exit(1)

    try:
        schema_class = load_schema(schema)
        ai_client = AIClient(api_key=api_key, base_url=base_url, model=model)
        enforcer = SchemaEnforcer(ai_client=ai_client, max_retries=max_retries)

        console.print(Panel(f"⚡ 调用 AI API...", title=f"尝试 1"))
        result = enforcer.enforce(schema=schema_class, prompt=prompt)

        if result.success:
            console.print(Panel(
                f"✅ 经过 {result.attempts} 次尝试生成有效 JSON\n\n{result.data}",
                title="成功"
            ))

            if output:
                import json
                output.write_text(json.dumps(result.data, indent=2, ensure_ascii=False))
                console.print(f"[green]已保存到 {output}[/green]")
        else:
            console.print(Panel(f"❌ 验证失败: {result.error}", title="失败"))
            raise typer.Exit(1)

    except typer.Exit:
        raise
    except Exception as e:
        console.print(f"[red]错误: {e}[/red]")
        raise typer.Exit(1)

if __name__ == "__main__":
    app()
