from app.core.database import SessionLocal
from app.models.agent import Agent, AgentRun
from app.services.executor import run_workflow
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.execute_agent_run")
def execute_agent_run(agent_id: str, run_id: str) -> None:
    db = SessionLocal()
    try:
        agent = db.get(Agent, agent_id)
        run = db.get(AgentRun, run_id)
        if not agent or not run:
            raise ValueError("Agent or run not found")
        run_workflow(db, agent, run)
    finally:
        db.close()
