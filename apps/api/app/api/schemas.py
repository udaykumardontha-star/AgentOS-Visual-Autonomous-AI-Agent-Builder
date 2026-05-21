from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class AgentCreate(BaseModel):
    name: str
    description: str = ""
    workflow: dict[str, Any]


class AgentOut(AgentCreate):
    id: str
    created_at: datetime

    class Config:
        from_attributes = True


class RunCreate(BaseModel):
    input: dict[str, Any] = Field(default_factory=dict)


class RunOut(BaseModel):
    id: str
    agent_id: str
    input: dict[str, Any]
    status: str
    result: dict[str, Any] | None
    token_usage: int
    cost_usd_cents: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TraceOut(BaseModel):
    id: str
    run_id: str
    step_index: int
    event_type: str
    node_id: str | None
    message: str
    payload: dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


class ApprovalDecision(BaseModel):
    approved: bool
