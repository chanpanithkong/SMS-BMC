import uuid
from dataclasses import dataclass, field
from typing import Callable

from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, set_rls_context
from app.core.exceptions import AppException, forbidden
from app.core.security import decode_token
from app.models.academic import Enrollment, SchoolClass, TeacherAssignment
from app.models.iam import AuthSession, Permission, Role, RolePermission, User, UserRole
from app.models.student import StudentGuardian


@dataclass
class Principal:
    user: User
    school_id: uuid.UUID
    roles: list[str]
    permissions: set[str]
    scopes: dict[str, str] = field(default_factory=dict)
    default_scope: str = "SELF"
    session_id: str | None = None

    def has_permission(self, code: str) -> bool:
        return code in self.permissions

    def has_any_permission(self, *codes: str) -> bool:
        return any(c in self.permissions for c in codes)

    def has_role(self, role_code: str) -> bool:
        return role_code in self.roles

    def effective_scope(self, permission_code: str | None = None) -> str:
        if permission_code and permission_code in self.scopes:
            return self.scopes[permission_code]
        return self.default_scope


SCOPE_RANK = {"ALL": 4, "ASSIGNED_CLASSES": 3, "LINKED_STUDENTS": 2, "SELF": 1, "NONE": 0}


def _extract_token(request: Request) -> str | None:
    auth = request.headers.get("Authorization")
    if auth and auth.lower().startswith("bearer "):
        return auth.split(" ", 1)[1].strip()
    cookie_token = request.cookies.get("sms_access_token")
    if cookie_token:
        return cookie_token
    return None


async def get_current_principal(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> Principal:
    token = _extract_token(request)
    if not token:
        raise AppException(401, "UNAUTHORIZED", "Authentication required")

    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise AppException(401, "INVALID_TOKEN", "Invalid or expired access token")

    user_id_str = payload.get("sub")
    session_id_str = payload.get("jti")
    if not user_id_str:
        raise AppException(401, "INVALID_TOKEN", "Invalid token subject")

    try:
        user_uuid = uuid.UUID(user_id_str)
    except ValueError:
        raise AppException(401, "INVALID_TOKEN", "Invalid user identifier")

    user = await db.get(User, user_uuid)
    if not user or user.status != "ACTIVE":
        raise AppException(401, "ACCOUNT_INACTIVE", "User account is not active")

    if session_id_str:
        try:
            sess_uuid = uuid.UUID(session_id_str)
            sess = await db.get(AuthSession, sess_uuid)
            if sess and sess.revoked_at is not None:
                raise AppException(401, "SESSION_REVOKED", "Session has been revoked")
        except ValueError:
            pass

    await set_rls_context(db, str(user.school_id))

    role_rows = (
        await db.execute(
            select(Role)
            .join(UserRole, UserRole.role_id == Role.id)
            .where(UserRole.user_id == user.id, Role.is_active.is_(True))
        )
    ).scalars().all()

    role_codes = [r.code for r in role_rows]
    role_ids = [r.id for r in role_rows]

    default_scope = "NONE"
    for r in role_rows:
        if SCOPE_RANK.get(r.default_scope, 0) > SCOPE_RANK.get(default_scope, 0):
            default_scope = r.default_scope

    permissions: set[str] = set()
    scopes: dict[str, str] = {}

    if role_ids:
        rp_rows = (
            await db.execute(
                select(Permission.code, RolePermission.scope_override, Role.default_scope)
                .join(RolePermission, RolePermission.permission_id == Permission.id)
                .join(Role, Role.id == RolePermission.role_id)
                .where(RolePermission.role_id.in_(role_ids))
            )
        ).all()
        for perm_code, scope_override, role_scope in rp_rows:
            permissions.add(perm_code)
            eff = scope_override or role_scope
            prev = scopes.get(perm_code, "NONE")
            if SCOPE_RANK.get(eff, 0) > SCOPE_RANK.get(prev, 0):
                scopes[perm_code] = eff

    return Principal(
        user=user,
        school_id=user.school_id,
        roles=role_codes,
        permissions=permissions,
        scopes=scopes,
        default_scope=default_scope,
        session_id=session_id_str,
    )


def require_permission(*codes: str) -> Callable:
    async def _dep(principal: Principal = Depends(get_current_principal)) -> Principal:
        if not principal.has_any_permission(*codes):
            forbidden(f"Missing required permission: {' or '.join(codes)}")
        return principal

    return _dep


async def get_scoped_class_ids(db: AsyncSession, principal: Principal) -> set[uuid.UUID] | None:
    """Returns None if scope is ALL, otherwise set of class IDs the teacher is assigned to."""
    if principal.default_scope == "ALL":
        return None
    if principal.default_scope == "ASSIGNED_CLASSES" and principal.user.staff_id:
        assigned_cs = (
            await db.execute(
                select(TeacherAssignment.class_subject_id).where(
                    TeacherAssignment.staff_id == principal.user.staff_id,
                    TeacherAssignment.end_date.is_(None),
                )
            )
        ).scalars().all()
        class_ids: set[uuid.UUID] = set()
        if assigned_cs:
            from app.models.academic import ClassSubject
            cs_classes = (
                await db.execute(
                    select(ClassSubject.class_id).where(ClassSubject.id.in_(assigned_cs))
                )
            ).scalars().all()
            class_ids.update(cs_classes)
        homeroom_classes = (
            await db.execute(
                select(SchoolClass.id).where(SchoolClass.homeroom_staff_id == principal.user.staff_id)
            )
        ).scalars().all()
        class_ids.update(homeroom_classes)
        return class_ids
    return set()


async def get_scoped_student_ids(db: AsyncSession, principal: Principal) -> set[uuid.UUID] | None:
    """Returns None if scope is ALL, otherwise the exact set of student UUIDs within record scope (BR-SEC-002)."""
    if principal.default_scope == "ALL":
        return None
    if principal.default_scope == "SELF":
        return {principal.user.student_id} if principal.user.student_id else set()
    if principal.default_scope == "LINKED_STUDENTS":
        if not principal.user.guardian_id:
            return set()
        rows = (
            await db.execute(
                select(StudentGuardian.student_id).where(
                    StudentGuardian.guardian_id == principal.user.guardian_id,
                    StudentGuardian.portal_access.is_(True),
                    StudentGuardian.valid_to.is_(None),
                )
            )
        ).scalars().all()
        return set(rows)
    if principal.default_scope == "ASSIGNED_CLASSES":
        class_ids = await get_scoped_class_ids(db, principal)
        if not class_ids:
            return set()
        rows = (
            await db.execute(
                select(Enrollment.student_id).where(
                    Enrollment.class_id.in_(class_ids),
                    Enrollment.status == "ACTIVE",
                )
            )
        ).scalars().all()
        return set(rows)
    return set()
