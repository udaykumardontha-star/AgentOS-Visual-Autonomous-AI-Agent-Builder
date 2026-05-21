import json
import subprocess
import sys
import tempfile
from typing import Any

import httpx
from bs4 import BeautifulSoup
from sqlalchemy import create_engine, text
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.services.memory import memory_store


IRREVERSIBLE_TOOLS = {"send_email", "delete_record"}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
def web_search(query: str) -> dict[str, Any]:
    if not settings.tavily_api_key:
        return {"query": query, "results": [{"title": "Demo result", "url": "https://example.com", "content": f"Mock search result for {query}"}]}
    response = httpx.post(
        "https://api.tavily.com/search",
        json={"api_key": settings.tavily_api_key, "query": query, "max_results": 5},
        timeout=20,
    )
    response.raise_for_status()
    return response.json()


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
def scrape_page(url: str) -> dict[str, Any]:
    response = httpx.get(url, timeout=20, follow_redirects=True)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.extract()
    text = " ".join(soup.get_text(" ").split())
    return {"url": url, "text": text[:12000]}


def send_email(to: str, subject: str, body: str) -> dict[str, Any]:
    if not settings.sendgrid_api_key:
        return {"sent": False, "demo": True, "to": to, "subject": subject, "body": body}
    response = httpx.post(
        "https://api.sendgrid.com/v3/mail/send",
        headers={"Authorization": f"Bearer {settings.sendgrid_api_key}"},
        json={
            "personalizations": [{"to": [{"email": to}]}],
            "from": {"email": settings.sendgrid_from_email},
            "subject": subject,
            "content": [{"type": "text/plain", "value": body}],
        },
        timeout=20,
    )
    response.raise_for_status()
    return {"sent": True, "status_code": response.status_code}


def execute_python(code: str) -> dict[str, Any]:
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as handle:
        handle.write(code)
        path = handle.name
    proc = subprocess.run(
        [sys.executable, path],
        capture_output=True,
        text=True,
        timeout=8,
    )
    return {"stdout": proc.stdout, "stderr": proc.stderr, "returncode": proc.returncode}


def query_database(natural_language: str) -> dict[str, Any]:
    question = natural_language.lower()
    if "token" in question:
        sql = "select agent_id, sum(token_usage) as tokens from agent_runs group by agent_id order by tokens desc limit 10"
    elif "cost" in question:
        sql = "select agent_id, sum(cost_usd_cents) as cost_usd_cents from agent_runs group by agent_id order by cost_usd_cents desc limit 10"
    else:
        sql = "select status, count(*) as runs from agent_runs group by status order by status"
    engine = create_engine(settings.database_url, pool_pre_ping=True)
    with engine.connect() as connection:
        rows = [dict(row._mapping) for row in connection.execute(text(sql)).fetchall()]
    return {
        "question": natural_language,
        "generated_sql": sql,
        "rows": rows,
        "note": "Schema-safe demo Text-to-SQL adapter over agent run tables.",
    }


def remember(agent_id: str, text: str) -> dict[str, Any]:
    return memory_store.remember(agent_id, text)


def recall(agent_id: str, query: str) -> dict[str, Any]:
    return memory_store.recall(agent_id, query)


def invoke_tool(agent_id: str, name: str, args: dict[str, Any]) -> dict[str, Any]:
    registry = {
        "web_search": web_search,
        "scrape_page": scrape_page,
        "send_email": send_email,
        "execute_python": execute_python,
        "query_database": query_database,
        "remember": lambda text: remember(agent_id, text),
        "recall": lambda query: recall(agent_id, query),
    }
    if name not in registry:
        raise ValueError(f"Unknown tool: {name}")
    return registry[name](**args)


def parse_tool_args(raw: Any) -> dict[str, Any]:
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str) and raw.strip():
        return json.loads(raw)
    return {}
