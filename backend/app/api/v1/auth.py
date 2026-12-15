import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.deps import Principal, get_current_principal
from app.core.exceptions import AppException, unprocessable
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    decrypt_secret,
    encrypt_secret,
    generate_recovery_codes,
    generate_totp_secret,
    get_totp_uri,
    hash_password,
    hash_token,
    validate_password_policy,
    verify_password,
    verify_totp,
)
from app.models.iam import AuthSession, Role, School, User, UserRole
from app.services.domain_service import write_audit_log

router = APIRouter(prefix="/auth", tags=["Authentication"])
settings = get_settings()


class LoginRequest(BaseModel):
    username: str
    password: str
    totp_code: str | None = None


class RefreshRequest(BaseModel):
    refresh_token: str | None = None


class PasswordChangeRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


class MfaVerifyRequest(BaseModel):
    totp_code: str


@router.post("/login")
async def login(
    body: LoginRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    user = (
        await db.execute(select(User).where(User.username == body.username.strip()))
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if not user:
        raise AppException(401, "INVALID_CREDENTIALS", "Invalid username or password")

    if user.locked_until and user.locked_until > now:
        await write_audit_log(
            db,
            school_id=user.school_id,
            actor_user_id=user.id,
            actor_name=user.display_name,
            actor_roles=[],
            action="auth.login.locked",
            entity_type="user",
            entity_id=user.id,
            ip_address=request.client.host if request.client else None,
            outcome="DENIED",
        )
        await db.commit()
        raise AppException(401, "ACCOUNT_LOCKED", "Account is temporarily locked due to failed attempts")

    if user.status != "ACTIVE":
        raise AppException(401, "ACCOUNT_INACTIVE", "User account is not active")

    if not verify_password(body.password, user.password_hash):
        user.failed_login_count += 1
        if user.failed_login_count >= settings.LOGIN_MAX_FAILED_ATTEMPTS:
            user.locked_until = now + timedelta(minutes=settings.LOGIN_LOCKOUT_MINUTES)
        await write_audit_log(
            db,
            school_id=user.school_id,
            actor_user_id=user.id,
            actor_name=user.display_name,
            actor_roles=[],
            action="auth.login.failed",
            entity_type="user",
            entity_id=user.id,
            changes={"failed_login_count": user.failed_login_count},
            ip_address=request.client.host if request.client else None,
            outcome="FAILED",
        )
        await db.commit()
        raise AppException(401, "INVALID_CREDENTIALS", "Invalid username or password")

    if user.mfa_enabled and user.mfa_secret_encrypted:
        if not body.totp_code:
            return {"mfa_required": True, "message": "TOTP verification code required"}
        secret = decrypt_secret(user.mfa_secret_encrypted)
        if not verify_totp(secret, body.totp_code):
            raise AppException(401, "INVALID_TOTP", "Invalid authenticator code")

    user.failed_login_count = 0
    user.locked_until = None
    user.last_login_at = now

    role_rows = (
        await db.execute(
            select(Role)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(UserRole.user_id == user.id, Role.is_active.is_(True))
        )
    ).scalars().all()
    role_codes = [r.code for r in role_rows]

    family_id = uuid.uuid4()
    refresh_token = create_refresh_token(str(user.id), str(family_id))
    sess = AuthSession(
        user_id=user.id,
        refresh_token_hash=hash_token(refresh_token),
        family_id=family_id,
        expires_at=now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    db.add(sess)
    await db.flush()

    access_token = create_access_token(
        subject=str(user.id),
        school_id=str(user.school_id),
        roles=role_codes,
        session_id=str(sess.id),
    )

    await write_audit_log(
        db,
        school_id=user.school_id,
        actor_user_id=user.id,
        actor_name=user.display_name,
        actor_roles=role_codes,
        action="auth.login.success",
        entity_type="user",
        entity_id=user.id,
        ip_address=request.client.host if request.client else None,
        outcome="SUCCESS",
    )
    await db.commit()

    response.set_cookie(
        "sms_access_token", access_token, httponly=True, samesite="lax", max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )
    response.set_cookie(
        "sms_refresh_token", refresh_token, httponly=True, samesite="lax", max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": {
            "id": str(user.id),
            "username": user.username,
            "display_name": user.display_name,
            "email": user.email,
            "roles": role_codes,
            "school_id": str(user.school_id),
            "preferred_language": user.preferred_language,
            "mfa_enabled": user.mfa_enabled,
        },
    }


@router.post("/refresh")
async def refresh_tokens(
    body: RefreshRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    raw_token = body.refresh_token or request.cookies.get("sms_refresh_token")
    if not raw_token:
        raise AppException(401, "MISSING_REFRESH_TOKEN", "Refresh token is required")

    payload = decode_token(raw_token)
    if not payload or payload.get("type") != "refresh":
        raise AppException(401, "INVALID_REFRESH_TOKEN", "Invalid refresh token")

    thash = hash_token(raw_token)
    sess = (
        await db.execute(select(AuthSession).where(AuthSession.refresh_token_hash == thash))
    ).scalar_one_or_none()
    now = datetime.now(timezone.utc)

    if not sess or sess.revoked_at is not None:
        # Refresh token reuse detected -> revoke entire token family!
        if sess:
            await db.execute(
                update(AuthSession)
                .where(AuthSession.family_id == sess.family_id, AuthSession.revoked_at.is_(None))
                .values(revoked_at=now)
            )
            await db.commit()
        raise AppException(401, "REFRESH_TOKEN_REVOKED", "Refresh token revoked or reused")

    user = await db.get(User, sess.user_id)
    if not user or user.status != "ACTIVE":
        raise AppException(401, "ACCOUNT_INACTIVE", "User account is not active")

    sess.revoked_at = now
    new_refresh = create_refresh_token(str(user.id), str(sess.family_id))
    new_sess = AuthSession(
        user_id=user.id,
        refresh_token_hash=hash_token(new_refresh),
        family_id=sess.family_id,
        expires_at=now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    db.add(new_sess)
    await db.flush()

    role_rows = (
        await db.execute(
            select(Role.code).join(UserRole, UserRole.role_id == Role.id).where(UserRole.user_id == user.id)
        )
    ).scalars().all()
    new_access = create_access_token(str(user.id), str(user.school_id), list(role_rows), str(new_sess.id))
    await db.commit()

    response.set_cookie("sms_access_token", new_access, httponly=True, samesite="lax")
    response.set_cookie("sms_refresh_token", new_refresh, httponly=True, samesite="lax")
    return {"access_token": new_access, "refresh_token": new_refresh, "token_type": "bearer"}


@router.post("/logout")
async def logout(
    response: Response,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    if principal.session_id:
        try:
            sess = await db.get(AuthSession, uuid.UUID(principal.session_id))
            if sess:
                await db.execute(
                    update(AuthSession)
                    .where(AuthSession.family_id == sess.family_id, AuthSession.revoked_at.is_(None))
                    .values(revoked_at=now)
                )
        except ValueError:
            pass
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="auth.logout",
        entity_type="user",
        entity_id=principal.user.id,
    )
    await db.commit()
    response.delete_cookie("sms_access_token")
    response.delete_cookie("sms_refresh_token")
    return {"status": "signed_out"}


@router.get("/me")
async def get_me(
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    school = await db.get(School, principal.school_id)
    return {
        "id": str(principal.user.id),
        "username": principal.user.username,
        "display_name": principal.user.display_name,
        "email": principal.user.email,
        "phone": principal.user.phone,
        "roles": principal.roles,
        "permissions": sorted(principal.permissions),
        "default_scope": principal.default_scope,
        "preferred_language": principal.user.preferred_language,
        "mfa_enabled": principal.user.mfa_enabled,
        "school": {
            "id": str(school.id) if school else str(principal.school_id),
            "code": school.code if school else "BMC-MAIN",
            "name_en": school.name_en if school else "BMC International School",
            "name_km": school.name_km if school else "",
        },
        "student_id": str(principal.user.student_id) if principal.user.student_id else None,
        "guardian_id": str(principal.user.guardian_id) if principal.user.guardian_id else None,
        "staff_id": str(principal.user.staff_id) if principal.user.staff_id else None,
    }


@router.post("/password/change")
async def change_password(
    body: PasswordChangeRequest,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    if not verify_password(body.current_password, principal.user.password_hash):
        unprocessable("INVALID_CURRENT_PASSWORD", "Current password is incorrect")
    errs = validate_password_policy(body.new_password)
    if errs:
        unprocessable("PASSWORD_POLICY_VIOLATION", "; ".join(errs), details=errs)

    principal.user.password_hash = hash_password(body.new_password)
    principal.user.must_change_password = False
    now = datetime.now(timezone.utc)
    if principal.session_id:
        await db.execute(
            update(AuthSession)
            .where(AuthSession.user_id == principal.user.id, AuthSession.id != uuid.UUID(principal.session_id))
            .values(revoked_at=now)
        )
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="auth.password.changed",
        entity_type="user",
        entity_id=principal.user.id,
    )
    await db.commit()
    return {"status": "password_updated"}


@router.get("/sessions")
async def list_sessions(
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(AuthSession)
            .where(AuthSession.user_id == principal.user.id)
            .order_by(AuthSession.created_at.desc())
            .limit(20)
        )
    ).scalars().all()
    return [
        {
            "id": str(s.id),
            "created_at": s.created_at.isoformat(),
            "expires_at": s.expires_at.isoformat(),
            "revoked_at": s.revoked_at.isoformat() if s.revoked_at else None,
            "ip_address": s.ip_address,
            "user_agent": s.user_agent,
            "is_current": str(s.id) == principal.session_id,
        }
        for s in rows
    ]


@router.delete("/sessions/{session_id}")
async def revoke_session(
    session_id: uuid.UUID,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    sess = await db.get(AuthSession, session_id)
    if not sess or sess.user_id != principal.user.id:
        raise AppException(404, "SESSION_NOT_FOUND", "Session not found")
    sess.revoked_at = datetime.now(timezone.utc)
    await db.commit()
    return {"status": "revoked"}


@router.post("/mfa/enrol")
async def enroll_mfa(
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    secret = generate_totp_secret()
    principal.user.mfa_secret_encrypted = encrypt_secret(secret)
    await db.commit()
    return {
        "secret": secret,
        "provisioning_uri": get_totp_uri(secret, principal.user.username),
    }


@router.post("/mfa/verify")
async def verify_mfa_enrollment(
    body: MfaVerifyRequest,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    if not principal.user.mfa_secret_encrypted:
        unprocessable("MFA_NOT_INITIATED", "Enroll MFA first")
    secret = decrypt_secret(principal.user.mfa_secret_encrypted)
    if not verify_totp(secret, body.totp_code):
        unprocessable("INVALID_TOTP", "Invalid authenticator code")
    principal.user.mfa_enabled = True
    codes = generate_recovery_codes()
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="auth.mfa.enabled",
        entity_type="user",
        entity_id=principal.user.id,
    )
    await db.commit()
    return {"mfa_enabled": True, "recovery_codes": codes}


@router.post("/mfa/disable")
async def disable_mfa(
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    principal.user.mfa_enabled = False
    principal.user.mfa_secret_encrypted = None
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="auth.mfa.disabled",
        entity_type="user",
        entity_id=principal.user.id,
    )
    await db.commit()
    return {"mfa_enabled": False}
