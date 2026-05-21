from typing import Any

from app.core.config import settings


TOOL_DEFS = [
    {"name": "web_search", "description": "Search the web with Tavily", "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "scrape_page", "description": "Scrape cleaned text from a URL", "input_schema": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}},
    {"name": "send_email", "description": "Send an email via SendGrid", "input_schema": {"type": "object", "properties": {"to": {"type": "string"}, "subject": {"type": "string"}, "body": {"type": "string"}}, "required": ["to", "subject", "body"]}},
    {"name": "execute_python", "description": "Run short sandboxed Python snippets", "input_schema": {"type": "object", "properties": {"code": {"type": "string"}}, "required": ["code"]}},
    {"name": "query_database", "description": "Answer a question using PostgreSQL", "input_schema": {"type": "object", "properties": {"natural_language": {"type": "string"}}, "required": ["natural_language"]}},
    {"name": "remember", "description": "Store long-term memory in ChromaDB", "input_schema": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}},
    {"name": "recall", "description": "Recall relevant long-term memories", "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
]


class ClaudeClient:
    def think(self, prompt: str, context: dict[str, Any]) -> dict[str, Any]:
        if not settings.anthropic_api_key:
            topic = context.get("input", {}).get("topic") or context.get("input", {}).get("question") or "the requested task"
            return {
                "text": f"Demo reasoning: break down {topic}, use configured tools, then produce an auditable result.",
                "token_usage": 420,
            }

        import anthropic

        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        message = client.messages.create(
            model="claude-3-5-sonnet-20240620",
            max_tokens=1200,
            tools=TOOL_DEFS,
            messages=[{"role": "user", "content": f"{prompt}\n\nContext: {context}"}],
        )
        text = "\n".join(block.text for block in message.content if getattr(block, "type", None) == "text")
        return {"text": text, "token_usage": message.usage.input_tokens + message.usage.output_tokens}


claude = ClaudeClient()
