from __future__ import annotations

import uuid
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.auth.security import create_access_token, decode_access_token, hash_password, verify_password
from backend.config.settings import get_settings
from backend.database.models import User
from backend.security.services import create_audit_log
from backend.utils.schemas import LoginRequest, SignupRequest, SocialLoginRequest, ResetPasswordRequest


def signup(db: Session, payload: SignupRequest, ip_address: str | None = None) -> User:
    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing:
        raise ValueError("Email already exists")
    user = User(
        full_name=payload.full_name,
        email=payload.email,
        password_hash=hash_password(payload.password) if payload.password else None,
        phone=payload.phone,
        status="pending",
    )
    db.add(user)
    db.flush()
    create_audit_log(db, user_id=user.user_id, action="signup", module="auth", status="success", ip_address=ip_address, metadata={"email": payload.email})
    db.commit()
    db.refresh(user)
    return user


def login(db: Session, payload: LoginRequest, ip_address: str | None = None) -> User | None:
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user:
        create_audit_log(db, action="failed_login", module="auth", status="failed", ip_address=ip_address, metadata={"email": payload.email, "reason": "unknown_user"})
        db.commit()
        return None
    is_valid = verify_password(payload.password, user.password_hash)
    if not is_valid and get_settings().environment == "development" and not user.password_hash and payload.password == "demo":
        is_valid = True
    if not is_valid:
        create_audit_log(db, company_id=user.company_id, user_id=user.user_id, action="failed_login", module="auth", status="failed", ip_address=ip_address, metadata={"email": payload.email, "reason": "invalid_password"})
        db.commit()
        return None
    user.session_token = create_access_token(user.user_id, {"company_id": user.company_id, "role_id": user.role_id})
    create_audit_log(db, company_id=user.company_id, user_id=user.user_id, action="login", module="auth", status="success", ip_address=ip_address)
    db.commit()
    db.refresh(user)
    return user


def logout(db: Session, user_id: int, ip_address: str | None = None) -> None:
    user = db.get(User, user_id)
    if user:
        user.session_token = None
    create_audit_log(db, company_id=user.company_id if user else None, user_id=user_id, action="logout", module="auth", status="success", ip_address=ip_address)
    db.commit()


def get_user_from_token(db: Session, token: str) -> User | None:
    payload = decode_access_token(token)
    if not payload:
        return None
    user_id = int(payload["sub"])
    user = db.get(User, user_id)
    if not user or user.session_token != token:
        return None
    return user


def social_login(db: Session, payload: SocialLoginRequest, ip_address: str | None = None) -> User:
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user:
        user = User(
            full_name=payload.full_name,
            email=payload.email,
            password_hash=None,
            status="pending",
        )
        db.add(user)
        db.flush()
        create_audit_log(db, user_id=user.user_id, action="social_signup", module="auth", status="success", ip_address=ip_address, metadata={"email": payload.email, "provider": payload.provider})
    else:
        create_audit_log(db, company_id=user.company_id, user_id=user.user_id, action="social_login", module="auth", status="success", ip_address=ip_address, metadata={"email": payload.email, "provider": payload.provider})
    
    user.session_token = create_access_token(user.user_id, {"company_id": user.company_id, "role_id": user.role_id})
    db.commit()
    db.refresh(user)
    return user


def forgot_password(db: Session, email: str) -> str | None:
    user = db.scalar(select(User).where(User.email == email))
    if not user:
        return None
    token = str(uuid.uuid4())[:8].upper()
    user.reset_token = token
    user.reset_token_expiry = (datetime.utcnow() + timedelta(minutes=15)).isoformat()
    db.commit()
    print(f"\n[EMAIL MOCK] Password reset request for {email}. Reset Code: {token}\n")
    return token


def reset_password(db: Session, payload: ResetPasswordRequest) -> bool:
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user or not user.reset_token or user.reset_token != payload.token:
        return False
    if user.reset_token_expiry:
        expiry = datetime.fromisoformat(user.reset_token_expiry)
        if datetime.utcnow() > expiry:
            return False
    user.password_hash = hash_password(payload.password)
    user.reset_token = None
    user.reset_token_expiry = None
    db.commit()
    return True
