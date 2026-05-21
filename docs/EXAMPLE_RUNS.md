# Example Agent Runs

## Research Agent

Input:

```json
{ "topic": "AI workflow orchestration", "email": "demo@example.com" }
```

Trace:

1. `trigger` receives the topic and email.
2. `llm_thought` plans the research workflow with Claude, or deterministic demo reasoning without an API key.
3. `tool_call` invokes `web_search(query="AI workflow orchestration")`.
4. `tool_call` stores findings through `remember(...)` in ChromaDB.
5. `approval_required` pauses before `send_email`.
6. After approval, `tool_call` invokes SendGrid or records a demo email payload.
7. `run_succeeded` stores the final result and artifacts.

## Data Analyst Agent

Input:

```json
{ "question": "How many runs succeeded this week?" }
```

Trace:

1. Claude frames a SQL-safe analysis plan.
2. `query_database` generates the SQL adapter response.
3. `execute_python` produces chart data.
4. `output` creates the final analysis message.

## Lead Qualifier Agent

Input:

```json
{ "company": "Acme Robotics" }
```

Trace:

1. Claude chooses public qualification signals.
2. Tavily search gathers company context.
3. Python scoring emits a lead score.
4. The final trace replay records score, rationale, and status.
