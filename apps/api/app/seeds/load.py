from sqlalchemy.orm import Session

from app.models.agent import Agent
from app.seeds.templates import SEED_AGENTS


def seed_agents(db: Session) -> None:
    if db.query(Agent).count() > 0:
        return
    for item in SEED_AGENTS:
        db.add(Agent(**item))
    db.commit()
