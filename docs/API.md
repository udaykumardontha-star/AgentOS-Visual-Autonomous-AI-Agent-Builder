# AgentOS API

Base URL: `http://localhost:8000/api`

## Agents

- `GET /agents` lists saved agents.
- `POST /agents` creates an agent from `{ name, description, workflow }`.
- `GET /agents/{agent_id}` returns one agent.
- `PUT /agents/{agent_id}` replaces metadata and workflow JSON.

Workflow JSON is React Flow compatible:

```json
{
  "nodes": [
    { "id": "trigger", "type": "trigger", "position": { "x": 80, "y": 140 }, "data": { "kind": "trigger", "label": "Topic Trigger", "config": {} } }
  ],
  "edges": []
}
```

## Runs

- `POST /agents/{agent_id}/runs` starts an async Celery run with `{ "input": { ... } }`.
- `GET /runs` lists recent runs.
- `GET /runs/{run_id}` returns status, result, token usage, and cost.
- `GET /runs/{run_id}/trace` returns replayable trace events.
- `GET /runs/{run_id}/events` streams trace events via SSE.

SSE events use the `trace` event name and JSON payloads matching `TraceOut`.

## Approvals

- `POST /approvals/{approval_id}` with `{ "approved": true }`.

Irreversible tools such as `send_email` pause execution and emit an `approval_required` trace.

## Metrics

- `GET /metrics/summary` returns total agents, runs, statuses, tokens, and cost cents.
