def workflow_for(template: str) -> dict:
    base_positions = [(80, 140), (320, 140), (560, 140), (800, 140), (1040, 140)]

    def node(idx: int, node_id: str, kind: str, label: str, config: dict):
        x, y = base_positions[idx]
        return {"id": node_id, "type": kind, "position": {"x": x, "y": y}, "data": {"kind": kind, "label": label, "config": config}}

    if template == "research":
        nodes = [
            node(0, "trigger", "trigger", "Topic Trigger", {}),
            node(1, "think", "llm", "Plan Research", {"prompt": "Plan a concise research workflow for {topic}."}),
            node(2, "search", "tool", "Search Web", {"tool": "web_search", "args": {"query": "{topic}"}}),
            node(3, "memory", "tool", "Remember Findings", {"tool": "remember", "args": {"text": "Research findings for {topic}"}}),
            node(4, "email", "tool", "Email Report", {"tool": "send_email", "args": {"to": "{email}", "subject": "Research report: {topic}", "body": "Report generated for {topic}. See trace for sources."}}),
        ]
    elif template == "data":
        nodes = [
            node(0, "trigger", "trigger", "Question Trigger", {}),
            node(1, "think", "llm", "Frame Analysis", {"prompt": "Convert the user's question into a safe analytical plan."}),
            node(2, "query", "tool", "Query PostgreSQL", {"tool": "query_database", "args": {"natural_language": "{question}"}}),
            node(3, "chart", "tool", "Generate Chart Data", {"tool": "execute_python", "args": {"code": "print({'chart':'bar','series':[3,7,4]})"}}),
            node(4, "output", "output", "Analysis Output", {"template": "Analysis complete for: {question}"}),
        ]
    elif template == "lead":
        nodes = [
            node(0, "trigger", "trigger", "Company Trigger", {}),
            node(1, "think", "llm", "Lead Strategy", {"prompt": "Qualify this company and choose public signals to inspect."}),
            node(2, "search", "tool", "Search Company", {"tool": "web_search", "args": {"query": "{company} company funding customers"}}),
            node(3, "score", "tool", "Score Lead", {"tool": "execute_python", "args": {"code": "print({'score': 82, 'fit': 'high'})"}}),
            node(4, "output", "output", "Lead Summary", {"template": "Lead qualification complete for {company}"}),
        ]
    elif template == "support":
        nodes = [
            node(0, "trigger", "trigger", "Ticket Trigger", {}),
            node(1, "recall", "tool", "Recall Memory", {"tool": "recall", "args": {"query": "{ticket}"}}),
            node(2, "think", "llm", "Draft Reply", {"prompt": "Draft a support response using memory and ticket context."}),
            node(3, "condition", "condition", "Needs Escalation?", {"expression": "'refund' not in str(context['input']).lower()"}),
            node(4, "output", "output", "Support Reply", {"template": "Draft ready for ticket: {ticket}"}),
        ]
    else:
        nodes = [
            node(0, "trigger", "trigger", "Goal Trigger", {}),
            node(1, "think", "llm", "Task Plan", {"prompt": "Create a multi-step plan for the user's goal."}),
            node(2, "search", "tool", "Gather Context", {"tool": "web_search", "args": {"query": "{goal}"}}),
            node(3, "remember", "tool", "Save Lesson", {"tool": "remember", "args": {"text": "Completed workflow for {goal}"}}),
            node(4, "output", "output", "Final Answer", {"template": "Goal completed: {goal}"}),
        ]
    return {
        "nodes": nodes,
        "edges": [{"id": f"e-{nodes[i]['id']}-{nodes[i + 1]['id']}", "source": nodes[i]["id"], "target": nodes[i + 1]["id"]} for i in range(len(nodes) - 1)],
    }


SEED_AGENTS = [
    {"name": "Research Agent", "description": "Searches the web, summarizes findings, stores memory, and emails a report.", "workflow": workflow_for("research")},
    {"name": "Data Analyst Agent", "description": "Answers natural-language data questions with SQL, Python chart data, and a final report.", "workflow": workflow_for("data")},
    {"name": "Lead Qualifier Agent", "description": "Researches a company, scores fit, and records a qualification summary.", "workflow": workflow_for("lead")},
    {"name": "Support Triage Agent", "description": "Uses memory and policy checks to draft support replies.", "workflow": workflow_for("support")},
    {"name": "Ops Runbook Agent", "description": "Plans operational tasks, gathers context, stores lessons, and emits a replayable trace.", "workflow": workflow_for("ops")},
]
