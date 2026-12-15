import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, require_permission
from app.core.exceptions import conflict, forbidden, not_found, unprocessable
from app.core.rbac import RBAC_MODULES, SENSITIVE_PERMISSIONS
from app.core.security import hash_password
from app.models.iam import AuthSession, Permission, Role, RolePermission, User, UserRole
from app.services.domain_service import write_audit_log

router = APIRouter(tags=["IAM & RBAC"])


class UserCreate(BaseModel):
    username: str
    display_name: str
    email: str | None = None
    phone: str | None = None
    password: str = "Password123!"
    role_ids: list[uuid.UUID] = []
    staff_id: uuid.UUID | None = None
    guardian_id: uuid.UUID | None = None
    student_id: uuid.UUID | None = None


class UserRoleAssign(BaseModel):
    role_ids: list[uuid.UUID]
    reason: str = "Administrative update"


class UserStatusAction(BaseModel):
    reason: str = "Administrative action"


class RoleCreate(BaseModel):
    code: str
    name_en: str
    name_km: str | None = None
    default_scope: str = "ALL"


class RolePermissionsUpdate(BaseModel):
    permission_codes: list[str]
    reason: str = "RBAC policy update"


@router.get("/users")
async def list_users(
    q: str | None = None,
    status: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    principal: Principal = Depends(require_permission("user.view")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(User).where(User.school_id == principal.school_id)
    if status:
        stmt = stmt.where(User.status == status)
    if q:
        like = f"%{q}%"
        stmt = stmt.where((User.username.ilike(like)) | (User.display_name.ilike(like)) | (User.email.ilike(like)))
    total = (await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
    users = (await db.execute(stmt.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size))).scalars().all()

    items = []
    for u in users:
        r_rows = (
            await db.execute(select(Role.id, Role.code, Role.name_en).join(UserRole, UserRole.role_id == Role.id).where(UserRole.user_id == u.id))
        ).all()
        items.append({
            "id": str(u.id),
            "username": u.username,
            "display_name": u.display_name,
            "email": u.email,
            "phone": u.phone,
            "status": u.status,
            "mfa_enabled": u.mfa_enabled,
            "last_login_at": u.last_login_at.isoformat() if u.last_login_at else None,
            "roles": [{"id": str(rid), "code": rc, "name_en": rn} for rid, rc, rn in r_rows],
            "row_version": u.row_version,
        })
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.post("/users", status_code=201)
async def create_user(
    body: UserCreate,
    principal: Principal = Depends(require_permission("user.manage")),
    db: AsyncSession = Depends(get_db),
):
    dup = (await db.execute(select(User).where(User.school_id == principal.school_id, User.username == body.username.strip()))).scalar_one_or_none()
    if dup:
        conflict("DUPLICATE_USERNAME", f"Username '{body.username}' already exists")

    u = User(
        school_id=principal.school_id,
        username=body.username.strip(),
        display_name=body.display_name.strip(),
        email=body.email,
        phone=body.phone,
        password_hash=hash_password(body.password),
        status="ACTIVE",
        staff_id=body.staff_id,
        guardian_id=body.guardian_id,
        student_id=body.student_id,
    )
    db.add(u)
    await db.flush()

    for rid in body.role_ids:
        db.add(UserRole(user_id=u.id, role_id=rid, assigned_by=principal.user.id, reason="User created"))

    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="user.create",
        entity_type="user",
        entity_id=u.id,
        changes={"username": u.username, "role_ids": [str(r) for r in body.role_ids]},
    )
    await db.commit()
    return {"id": str(u.id), "username": u.username, "display_name": u.display_name, "status": u.status}


@router.post("/users/{user_id}/deactivate")
async def deactivate_user(
    user_id: uuid.UUID,
    body: UserStatusAction,
    principal: Principal = Depends(require_permission("user.manage")),
    db: AsyncSession = Depends(get_db),
):
    if user_id == principal.user.id:
        forbidden("You cannot deactivate your own account", code="SELF_DEACTIVATION_NOT_ALLOWED")

    target = await db.get(User, user_id)
    if not target or target.school_id != principal.school_id:
        not_found("User")

    # BR-SEC-003: At least one active SYSADMIN must always exist
    sys_role = (await db.execute(select(Role).where(Role.school_id == principal.school_id, Role.code == "SYSADMIN"))).scalar_one_or_none()
    if sys_role:
        active_sysadmins = (
            await db.execute(
                select(User.id)
                .join(UserRole, UserRole.user_id == User.id)
                .where(UserRole.role_id == sys_role.id, User.status == "ACTIVE")
            )
        ).scalars().all()
        if target.id in active_sysadmins and len(active_sysadmins) <= 1:
            unprocessable("LAST_SYSADMIN", "Cannot deactivate the last active System Administrator")

    target.status = "INACTIVE"
    now = datetime.now(timezone.utc)
    await db.execute(update(AuthSession).where(AuthSession.user_id == target.id, AuthSession.revoked_at.is_(None)).values(revoked_at=now))
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="user.deactivate",
        entity_type="user",
        entity_id=target.id,
        reason=body.reason,
    )
    await db.commit()
    return {"id": str(target.id), "status": target.status}


@router.post("/users/{user_id}/activate")
async def activate_user(
    user_id: uuid.UUID,
    body: UserStatusAction,
    principal: Principal = Depends(require_permission("user.manage")),
    db: AsyncSession = Depends(get_db),
):
    target = await db.get(User, user_id)
    if not target or target.school_id != principal.school_id:
        not_found("User")
    target.status = "ACTIVE"
    target.locked_until = None
    target.failed_login_count = 0
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="user.activate",
        entity_type="user",
        entity_id=target.id,
        reason=body.reason,
    )
    await db.commit()
    return {"id": str(target.id), "status": target.status}


@router.put("/users/{user_id}/roles")
async def assign_user_roles(
    user_id: uuid.UUID,
    body: UserRoleAssign,
    principal: Principal = Depends(require_permission("user.manage", "role.manage")),
    db: AsyncSession = Depends(get_db),
):
    # BR-SEC-003 / TST-086: No self-elevation
    if user_id == principal.user.id:
        await write_audit_log(
            db,
            school_id=principal.school_id,
            actor_user_id=principal.user.id,
            actor_name=principal.user.display_name,
            actor_roles=principal.roles,
            action="user.roles.self_elevation_blocked",
            entity_type="user",
            entity_id=user_id,
            outcome="DENIED",
        )
        await db.commit()
        forbidden("Users cannot assign roles or permissions to their own account (BR-SEC-003)", code="SELF_ASSIGNMENT")

    target = await db.get(User, user_id)
    if not target or target.school_id != principal.school_id:
        not_found("User")

    await db.execute(delete(UserRole).where(UserRole.user_id == target.id))
    for rid in body.role_ids:
        db.add(UserRole(user_id=target.id, role_id=rid, assigned_by=principal.user.id, reason=body.reason))

    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="user.roles.update",
        entity_type="user",
        entity_id=target.id,
        changes={"role_ids": [str(r) for r in body.role_ids]},
        reason=body.reason,
    )
    await db.commit()
    return {"user_id": str(target.id), "role_ids": [str(r) for r in body.role_ids]}


@router.get("/roles")
async def list_roles(
    principal: Principal = Depends(require_permission("role.manage", "user.view")),
    db: AsyncSession = Depends(get_db),
):
    roles = (await db.execute(select(Role).where(Role.school_id == principal.school_id).order_by(Role.code))).scalars().all()
    out = []
    for r in roles:
        perms = (
            await db.execute(
                select(Permission.code)
                .join(RolePermission, RolePermission.permission_id == Permission.id)
                .where(RolePermission.role_id == r.id)
            )
        ).scalars().all()
        user_count = (await db.execute(select(func.count()).where(UserRole.role_id == r.id))).scalar_one()
        out.append({
            "id": str(r.id),
            "code": r.code,
            "name_en": r.name_en,
            "name_km": r.name_km,
            "default_scope": r.default_scope,
            "is_system": r.is_system,
            "is_active": r.is_active,
            "permissions": sorted(perms),
            "user_count": user_count,
        })
    return {"roles": out, "modules": RBAC_MODULES}


@router.post("/roles", status_code=201)
async def create_role(
    body: RoleCreate,
    principal: Principal = Depends(require_permission("role.manage")),
    db: AsyncSession = Depends(get_db),
):
    dup = (await db.execute(select(Role).where(Role.school_id == principal.school_id, Role.code == body.code.upper()))).scalar_one_or_none()
    if dup:
        conflict("DUPLICATE_ROLE", f"Role code '{body.code}' already exists")
    r = Role(
        school_id=principal.school_id,
        code=body.code.upper(),
        name_en=body.name_en,
        name_km=body.name_km,
        default_scope=body.default_scope,
        is_system=False,
    )
    db.add(r)
    await db.commit()
    return {"id": str(r.id), "code": r.code, "name_en": r.name_en}


@router.put("/roles/{role_id}/permissions")
async def update_role_permissions(
    role_id: uuid.UUID,
    body: RolePermissionsUpdate,
    principal: Principal = Depends(require_permission("role.manage")),
    db: AsyncSession = Depends(get_db),
):
    role = await db.get(Role, role_id)
    if not role or role.school_id != principal.school_id:
        not_found("Role")

    perm_rows = (await db.execute(select(Permission).where(Permission.code.in_(body.permission_codes)))).scalars().all()
    found_codes = {p.code for p in perm_rows}
    unknown = set(body.permission_codes) - found_codes
    if unknown:
        unprocessable("UNKNOWN_PERMISSION", f"Unknown permissions: {', '.join(sorted(unknown))}")

    await db.execute(delete(RolePermission).where(RolePermission.role_id == role.id))
    for p in perm_rows:
        db.add(RolePermission(role_id=role.id, permission_id=p.id))

    sensitive_granted = sorted(found_codes & SENSITIVE_PERMISSIONS)
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="role.permissions.update",
        entity_type="role",
        entity_id=role.id,
        changes={"permission_count": len(found_codes), "sensitive_granted": sensitive_granted},
        reason=body.reason,
    )
    await db.commit()
    return {"role_id": str(role.id), "permissions": sorted(found_codes)}


@router.get("/permissions")
async def list_permissions(
    principal: Principal = Depends(require_permission("role.manage", "user.view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(select(Permission).order_by(Permission.module, Permission.code))).scalars().all()
    return [
        {"id": str(p.id), "code": p.code, "module": p.module, "description": p.description, "is_sensitive": p.is_sensitive}
        for p in rows
    ]
