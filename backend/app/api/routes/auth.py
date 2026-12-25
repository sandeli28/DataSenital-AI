from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.models import User
from app.schemas.auth import LoginRequest, AuthResponse
from app.security.auth import get_db, current_user, password_hash, verify_password, create_token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=AuthResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return AuthResponse(access_token=create_token(user.id, user.workspace_id), user={
        "id": user.id, "workspace_id": user.workspace_id, "email": user.email, "role": user.role
    })


@router.get("/me")
def me(user=Depends(current_user)):
    return user
