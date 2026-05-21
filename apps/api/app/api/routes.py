from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.schemas import AgentCreate, AgentOut, ApprovalDecision, RunCreate, RunOut, TraceOut
from app.core.database import get_db
from app.models.agent import Agent, AgentRun, ExecutionTrace, HumanApproval
from app.services.events import subscribe
from app.workers.tasks import execute_agent_run

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"ok": True}


@router.get("/agents", response_model=list[AgentOut])
def list_agents(db: Session = Depends(get_db)):
    return db.query(Agent).order_by(Agent.created_at.desc()).all()


@router.post("/agents", response_model=AgentOut)
def create_agent(payload: AgentCreate, db: Session = Depends(get_db)):
    agent = Agent(**payload.model_dump())
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


@router.get("/agents/{agent_id}", response_model=AgentOut)
def get_agent(agent_id: str, db: Session = Depends(get_db)):
    agent = db.get(Agent, agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    return agent


@router.put("/agents/{agent_id}", response_model=AgentOut)
def update_agent(agent_id: str, payload: AgentCreate, db: Session = Depends(get_db)):
    agent = db.get(Agent, agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    agent.name = payload.name
    agent.description = payload.description
    agent.workflow = payload.workflow
    db.commit()
    db.refresh(agent)
    return agent


@router.post("/agents/{agent_id}/runs", response_model=RunOut)
def start_run(agent_id: str, payload: RunCreate, db: Session = Depends(get_db)):
    agent = db.get(Agent, agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    run = AgentRun(agent_id=agent_id, input=payload.input)
    db.add(run)
    db.commit()
    db.refresh(run)
    execute_agent_run.delay(agent_id, run.id)
    return run


@router.get("/runs", response_model=list[RunOut])
def list_runs(db: Session = Depends(get_db)):
    return db.query(AgentRun).order_by(AgentRun.created_at.desc()).limit(100).all()


@router.get("/runs/{run_id}", response_model=RunOut)
def get_run(run_id: str, db: Session = Depends(get_db)):
    run = db.get(AgentRun, run_id)
    if not run:
        raise HTTPException(404, "Run not found")
    return run


@router.get("/runs/{run_id}/trace", response_model=list[TraceOut])
def get_trace(run_id: str, db: Session = Depends(get_db)):
    return db.query(ExecutionTrace).filter(ExecutionTrace.run_id == run_id).order_by(ExecutionTrace.step_index, ExecutionTrace.created_at).all()


@router.get("/runs/{run_id}/events")
async def stream_run_events(run_id: str):
    return StreamingResponse(subscribe(run_id), media_type="text/event-stream")


@router.post("/approvals/{approval_id}", response_model=dict)
def decide_approval(approval_id: str, payload: ApprovalDecision, db: Session = Depends(get_db)):
    approval = db.get(HumanApproval, approval_id)
    if not approval:
        raise HTTPException(404, "Approval not found")
    approval.approved = payload.approved
    db.commit()
    return {"approved": approval.approved}


@router.get("/metrics/summary")
def metrics_summary(db: Session = Depends(get_db)):
    by_status = {status.value: count for status, count in db.query(AgentRun.status, func.count(AgentRun.id)).group_by(AgentRun.status).all()}
    runs = db.query(AgentRun).count()
    agents = db.query(Agent).count()
    tokens = db.query(func.coalesce(func.sum(AgentRun.token_usage), 0)).scalar()
    cost = db.query(func.coalesce(func.sum(AgentRun.cost_usd_cents), 0)).scalar()
    return {"agents": agents, "runs": runs, "by_status": by_status, "token_usage": tokens, "cost_usd_cents": cost}


@router.get("/templates", response_model=list[AgentOut])
def templates(db: Session = Depends(get_db)):
    return db.query(Agent).order_by(Agent.created_at.asc()).limit(5).all()
