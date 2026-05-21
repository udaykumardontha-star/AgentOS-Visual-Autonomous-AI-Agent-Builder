from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import settings
from app.core.database import SessionLocal, init_db
from app.seeds.load import seed_agents

app = FastAPI(title="AgentOS API", version="0.1.0", description="Visual autonomous agent builder API with Celery execution and SSE traces.")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    init_db()
    db = SessionLocal()
    try:
        seed_agents(db)
    finally:
        db.close()


app.include_router(router, prefix="/api")
