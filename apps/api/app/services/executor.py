from datetime import datetime
from time import sleep
from typing import Any

from sqlalchemy.orm import Session

from app.models.agent import Agent, AgentRun, HumanApproval, RunStatus
from app.services.events import record_event
from app.services.llm import claude
from app.services.tools import IRREVERSIBLE_TOOLS, invoke_tool, parse_tool_args


class _InputFormat(dict):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def _ordered_nodes(workflow: dict[str, Any]) -> list[dict[str, Any]]:
    nodes = workflow.get("nodes", [])
    edges = workflow.get("edges", [])
    by_id = {node["id"]: node for node in nodes}
    targets = {edge["target"] for edge in edges}
    current = next((node for node in nodes if node["id"] not in targets), nodes[0] if nodes else None)
    ordered = []
    seen = set()
    while current and current["id"] not in seen:
        ordered.append(current)
        seen.add(current["id"])
        edge = next((edge for edge in edges if edge["source"] == current["id"]), None)
        current = by_id.get(edge["target"]) if edge else None
    return ordered or nodes


def _node_config(node: dict[str, Any]) -> dict[str, Any]:
    return node.get("data", {}).get("config", {})


def _invoke_with_retry(agent_id: str, name: str, args: dict[str, Any]) -> dict[str, Any]:
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            return invoke_tool(agent_id, name, args)
        except Exception as exc:
            last_error = exc
            sleep(2**attempt)
    raise last_error or RuntimeError("Tool failed")


def run_workflow(db: Session, agent: Agent, run: AgentRun) -> None:
    run.status = RunStatus.running
    run.updated_at = datetime.utcnow()
    db.commit()

    context: dict[str, Any] = {"input": run.input, "artifacts": {}, "last": None}
    step = 0

    try:
        for node in _ordered_nodes(agent.workflow):
            config = _node_config(node)
            kind = node.get("type") or node.get("data", {}).get("kind")
            label = node.get("data", {}).get("label", kind)
            record_event(db, run.id, step, "node_started", f"Started {label}", node["id"], {"kind": kind})

            if kind == "trigger":
                context["last"] = run.input
                record_event(db, run.id, step, "trigger", "Trigger received input", node["id"], run.input)
            elif kind == "llm":
                prompt = config.get("prompt", "Think through the next best step.").format_map(_InputFormat(run.input))
                result = claude.think(prompt, context)
                context["last"] = result["text"]
                run.token_usage += result["token_usage"]
                run.cost_usd_cents += max(1, round(result["token_usage"] * 0.003))
                record_event(db, run.id, step, "llm_thought", result["text"], node["id"], {"tokens": result["token_usage"]})
            elif kind == "tool":
                name = config.get("tool", "web_search")
                args = parse_tool_args(config.get("args", {}))
                args = {key: (value.format_map(_InputFormat(run.input)) if isinstance(value, str) else value) for key, value in args.items()}
                if name in IRREVERSIBLE_TOOLS:
                    approval = HumanApproval(run_id=run.id, action=name, payload=args)
                    db.add(approval)
                    run.status = RunStatus.awaiting_approval
                    db.commit()
                    record_event(db, run.id, step, "approval_required", f"Approval required before {name}", node["id"], {"approval_id": approval.id, "args": args})
                    for _ in range(300):
                        sleep(1)
                        db.refresh(approval)
                        if approval.approved is not None:
                            break
                    if approval.approved is not True:
                        record_event(db, run.id, step, "approval_skipped", f"{name} skipped until approval is granted", node["id"], {"approval_id": approval.id})
                        continue
                    run.status = RunStatus.running
                    db.commit()
                output = _invoke_with_retry(agent.id, name, args)
                context["last"] = output
                context["artifacts"][node["id"]] = output
                record_event(db, run.id, step, "tool_call", f"Called {name}", node["id"], {"args": args, "output": output})
            elif kind == "condition":
                expression = config.get("expression", "True")
                passed = bool(eval(expression, {"__builtins__": {}}, {"context": context}))
                context["last"] = passed
                record_event(db, run.id, step, "condition", f"Condition evaluated to {passed}", node["id"], {"expression": expression})
            elif kind == "output":
                template = config.get("template", "Done: {last}")
                result_text = template.format_map(_InputFormat({"last": context.get("last"), **run.input}))
                context["last"] = result_text
                record_event(db, run.id, step, "output", result_text, node["id"], {"artifacts": context["artifacts"]})

            record_event(db, run.id, step, "node_finished", f"Finished {label}", node["id"], {"last": context.get("last")})
            step += 1

        run.status = RunStatus.succeeded
        run.result = {"output": context.get("last"), "artifacts": context["artifacts"]}
        run.updated_at = datetime.utcnow()
        db.commit()
        record_event(db, run.id, step, "run_succeeded", "Run completed successfully", None, run.result)
    except Exception as exc:
        run.status = RunStatus.failed
        run.result = {"error": str(exc)}
        run.updated_at = datetime.utcnow()
        db.commit()
        record_event(db, run.id, step, "run_failed", str(exc), None, {"error": type(exc).__name__})
