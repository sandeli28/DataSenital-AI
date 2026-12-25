from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.session import engine
from app.db import models
from app.db.models import Workspace, User
from app.db.session import SessionLocal
from app.security.auth import password_hash
from app.api.routes.auth import router as auth_router
from app.api.routes.connections import router as connections_router
from app.api.routes.pipelines import router as pipelines_router
from app.api.routes.jobs import router as jobs_router
from app.api.routes.events import router as events_router
from app.api.routes.dashboard import router as dashboard_router
from app.api.routes.simulator import router as simulator_router
from app.api.routes.health import router as health_router
from app.api.routes.schedules import router as schedules_router
from app.api.routes.recommendations import router as recommendations_router
from app.api.routes.assistant import router as assistant_router


models.Base.metadata.create_all(bind=engine)

db = SessionLocal()
try:
    workspace = db.query(Workspace).first()
    if not workspace:
        workspace = Workspace(name="Local Workspace")
        db.add(workspace)
        db.flush()
        db.add(User(workspace_id=workspace.id, email="admin@datasentinel.local",
                    password_hash=password_hash("admin"), role="admin"))
        db.commit()
finally:
    db.close()

app = FastAPI(title="DataSentinel AI", version="1.0.0", docs_url="/docs")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8501"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

app.include_router(auth_router, prefix="/api/v1")
app.include_router(connections_router, prefix="/api/v1")
app.include_router(pipelines_router, prefix="/api/v1")
app.include_router(jobs_router, prefix="/api/v1")
app.include_router(events_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")
app.include_router(simulator_router, prefix="/api/v1")
app.include_router(health_router, prefix="/api/v1")
app.include_router(schedules_router, prefix="/api/v1")
app.include_router(recommendations_router, prefix="/api/v1")
app.include_router(assistant_router, prefix="/api/v1")
