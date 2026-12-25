import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, Header
import jwt
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db.models import User
from app.db.session import SessionLocal


settings = get_settings()


def password_hash(password: str) -> str:
    return hashlib.sha256((password + "datasentinel").encode()).hexdigest()


def verify_password(password: str, stored: str) -> bool:
    return stored == password_hash(password)


def create_token(user_id: str, workspace_id: str) -> str:
    payload = {
        "sub": user_id,
        "workspace_id": workspace_id,
        "exp": datetime.now(timezone.utc) + timedelta(hours=12),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def current_user(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing bearer token")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Missing bearer token")
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = db.query(User).filter(User.id == payload["sub"], User.is_active == 1).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid user")
    return {"id": user.id, "workspace_id": user.workspace_id, "email": user.email, "role": user.role}
