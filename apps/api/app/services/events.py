import json
from datetime import datetime
from typing import Any

import redis
from redis.asyncio import Redis
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.agent import ExecutionTrace


def channel_for(run_id: str) -> str:
    return f"runs:{run_id}:events"


def publish_event(run_id: str, event: dict[str, Any]) -> None:
    client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
    client.publish(channel_for(run_id), json.dumps(event, default=str))


def record_event(
    db: Session,
    run_id: str,
    step_index: int,
    event_type: str,
    message: str,
    node_id: str | None = None,
    payload: dict[str, Any] | None = None,
) -> ExecutionTrace:
    trace = ExecutionTrace(
        run_id=run_id,
        step_index=step_index,
        event_type=event_type,
        node_id=node_id,
        message=message,
        payload=payload or {},
    )
    db.add(trace)
    db.commit()
    db.refresh(trace)
    event = {
        "id": trace.id,
        "run_id": run_id,
        "step_index": step_index,
        "event_type": event_type,
        "node_id": node_id,
        "message": message,
        "payload": payload or {},
        "created_at": datetime.utcnow().isoformat(),
    }
    publish_event(run_id, event)
    return trace


async def subscribe(run_id: str):
    client = Redis.from_url(settings.redis_url, decode_responses=True)
    pubsub = client.pubsub()
    await pubsub.subscribe(channel_for(run_id))
    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                yield f"event: trace\ndata: {message['data']}\n\n"
    finally:
        await pubsub.unsubscribe(channel_for(run_id))
        await pubsub.close()
        await client.close()
