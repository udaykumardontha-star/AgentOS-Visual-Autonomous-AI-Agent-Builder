# AgentOS

AgentOS is a full-stack visual platform for building, deploying, and monitoring autonomous AI agents that run multi-step real-world workflows.

## Stack

- Frontend: Next.js 14, Tailwind, shadcn-style UI primitives, React Flow.
- Backend: FastAPI, Celery, Redis.
- Database: PostgreSQL for agents/runs/traces, ChromaDB for long-term memory.
- LLM: Claude API with tool definitions and local demo fallback.
- Real time: Server-Sent Events streamed from Redis pub/sub.

## Architecture

```text
React Flow UI
  -> FastAPI REST API
  -> PostgreSQL: agents, runs, trace events, approvals
  -> Celery worker
  -> Claude + tool adapters
  -> Redis pub/sub -> SSE live logs
  -> ChromaDB memory
```

The execution trace is persisted event by event, so every run is replayable from `GET /api/runs/{run_id}/trace`.

## Run Locally

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Web app: `http://localhost:3000`
- API docs: `http://localhost:8000/docs`
- ChromaDB: `http://localhost:8001`

API keys are optional for a demo. Without keys, Claude, Tavily, and SendGrid paths return deterministic mock outputs while preserving the trace and approval flow.

## Demo GIF Description

Record a 45-second GIF showing:

1. Open the Builder tab and select the seeded Research Agent.
2. Drag in a Tool Call node, connect it after LLM Think, and configure `web_search`.
3. Export the workflow JSON, then save the agent.
4. Run with `{ "topic": "AI agent observability", "email": "demo@example.com" }`.
5. Switch to Monitor and show live SSE events.
6. Approve the email step.
7. Open Replay and scrub through the full stored trace.

## Prebuilt Agents

Five seed agents are loaded on first startup:

- Research Agent
- Data Analyst Agent
- Lead Qualifier Agent
- Support Triage Agent
- Ops Runbook Agent

## Agent Tools

- `web_search(query)`: Tavily API with retry.
- `scrape_page(url)`: cleaned HTML text extraction.
- `send_email(to, subject, body)`: SendGrid, gated by human approval.
- `execute_python(code)`: subprocess sandbox with timeout.
- `query_database(natural_language)`: Text-to-SQL adapter placeholder.
- `remember(text)`: ChromaDB long-term memory write.
- `recall(query)`: ChromaDB semantic memory search.

## Human Approval

Irreversible tools emit an `approval_required` SSE event and create a database approval record. The UI can approve or decline through `POST /api/approvals/{approval_id}`.

## CI

GitHub Actions runs frontend typecheck/lint and backend tests. See `.github/workflows/ci.yml`.

More endpoint details are in [docs/API.md](docs/API.md), and replay examples are in [docs/EXAMPLE_RUNS.md](docs/EXAMPLE_RUNS.md).
