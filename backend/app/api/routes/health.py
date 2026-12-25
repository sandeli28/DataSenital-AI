from fastapi import APIRouter
from sqlalchemy import text
from app.db.session import engine

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
def live():
    return {"status": "LIVE"}


@router.get("/ready")
def ready():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "READY", "dependencies": {"database": "READY"}}
    except Exception:
        return {"status": "NOT_READY", "dependencies": {"database": "UNAVAILABLE"}}
