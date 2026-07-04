from __future__ import annotations

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from backend.auth import services
from backend.database.session import get_db
from backend.roles.services import get_workspace_routing
from backend.utils.schemas import LoginRequest, MessageResponse, SignupRequest, SocialLoginRequest, ForgotPasswordRequest, ResetPasswordRequest


router = APIRouter(prefix="/auth", tags=["auth"])


def _client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


@router.post("/signup")
def signup(payload: SignupRequest, request: Request, db: Session = Depends(get_db)):
    try:
        return services.signup(db, payload, _client_ip(request))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/login")
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = services.login(db, payload, _client_ip(request))
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    routing = get_workspace_routing(db, user.user_id)
    return {
        "user": user,
        "token": user.session_token,
        "token_type": "bearer",
        "status": user.status,
        "company_id": user.company_id,
        "department_id": user.department_id,
        "role_id": user.role_id,
        "workspace": routing["workspace"],
        "dashboard_type": routing["dashboard_type"],
        "sidebar_items": routing["sidebar_items"],
        "role_code": routing.get("role_code"),
        "permissions": routing["permissions"],
        "access_levels": routing["access_levels"],
    }


@router.post("/social")
def social_login(payload: SocialLoginRequest, request: Request, db: Session = Depends(get_db)):
    user = services.social_login(db, payload, _client_ip(request))
    routing = get_workspace_routing(db, user.user_id)
    return {
        "user": user,
        "token": user.session_token,
        "token_type": "bearer",
        "status": user.status,
        "company_id": user.company_id,
        "department_id": user.department_id,
        "role_id": user.role_id,
        "workspace": routing["workspace"],
        "dashboard_type": routing["dashboard_type"],
        "sidebar_items": routing["sidebar_items"],
        "role_code": routing.get("role_code"),
        "permissions": routing["permissions"],
        "access_levels": routing["access_levels"],
    }


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    token = services.forgot_password(db, payload.email)
    if not token:
        raise HTTPException(status_code=404, detail="Email not found")
    return {"message": "Reset code sent to email (check console output)", "token": token}


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    success = services.reset_password(db, payload)
    if not success:
        raise HTTPException(status_code=400, detail="Invalid token or expired code")
    return {"message": "Password reset successfully"}


@router.post("/logout", response_model=MessageResponse)
@router.post("/logout/{user_id}", response_model=MessageResponse)
def logout(request: Request, user_id: int | None = None, authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if user_id is None:
        user = _current_user(db, authorization)
        user_id = user.user_id
    services.logout(db, user_id, _client_ip(request))
    return MessageResponse(message="Logged out")


@router.get("/me")
def me(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = _current_user(db, authorization)
    routing = get_workspace_routing(db, user.user_id)
    return {
        "user": user,
        "status": user.status,
        "company_id": user.company_id,
        "department_id": user.department_id,
        "role_id": user.role_id,
        "workspace": routing["workspace"],
        "dashboard_type": routing["dashboard_type"],
        "sidebar_items": routing["sidebar_items"],
        "role_code": routing.get("role_code"),
        "permissions": routing["permissions"],
        "access_levels": routing["access_levels"],
    }


def _current_user(db: Session, authorization: str | None):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    token = authorization.split(" ", 1)[1].strip()
    user = services.get_user_from_token(db, token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return user
