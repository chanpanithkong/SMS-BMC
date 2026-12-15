import glob
import os
import uuid
from datetime import datetime, timezone
from typing import Any

import redis.asyncio as aioredis
from fastapi import APIRouter, Depends, File, Query, Response, UploadFile
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.deps import Principal, get_current_principal, require_permission
from app.core.exceptions import not_found
from app.models.academic import SchoolClass, Staff
from app.models.finance import Invoice, Payment
from app.models.iam import AuditLog, NumberingSequence, School, Setting, StoredFile, User
from app.models.student import Student
from app.services.domain_service import write_audit_log
from app.services.storage_service import (
    check_minio_health,
    generate_presigned_url,
    read_stored_file,
    validate_and_store_file,
)

router = APIRouter(tags=["System, Settings, Audit & Attachments"])
settings = get_settings()


class SchoolProfilePatch(BaseModel):
    name_en: str | None = None
    name_km: str | None = None
    name_zh: str | None = None
    address: str | None = None
    phone: str | None = None
    email: str | None = None
    default_currency: str | None = None


class SettingUpdate(BaseModel):
    value: Any


@router.get("/system/schools")
async def list_schools(
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(select(School).where(School.is_active.is_(True)).order_by(School.code))).scalars().all()
    return [
        {
            "id": str(s.id),
            "code": s.code,
            "name_en": s.name_en,
            "name_km": s.name_km,
            "name_zh": s.name_zh,
            "address": s.address,
            "phone": s.phone,
            "email": s.email,
            "default_currency": s.default_currency,
            "timezone": s.timezone,
        }
        for s in rows
    ]


@router.patch("/school-profile")
async def update_school_profile(
    body: SchoolProfilePatch,
    principal: Principal = Depends(require_permission("settings.manage")),
    db: AsyncSession = Depends(get_db),
):
    school = await db.get(School, principal.school_id)
    if not school:
        not_found("School")
    for field, val in body.model_dump(exclude_none=True).items():
        setattr(school, field, val)
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="school.profile.update",
        entity_type="school",
        entity_id=school.id,
        changes=body.model_dump(exclude_none=True),
    )
    await db.commit()
    return {"id": str(school.id), "name_en": school.name_en, "phone": school.phone, "email": school.email}


@router.get("/settings")
async def list_settings(
    principal: Principal = Depends(require_permission("settings.view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(select(Setting).where(Setting.school_id == principal.school_id).order_by(Setting.key))).scalars().all()
    return [{"id": str(s.id), "key": s.key, "value": s.value, "effective_from": str(s.effective_from)} for s in rows]


@router.put("/settings/{key:path}")
async def update_setting(
    key: str,
    body: SettingUpdate,
    principal: Principal = Depends(require_permission("settings.manage", "finance.policy.manage")),
    db: AsyncSession = Depends(get_db),
):
    row = (await db.execute(select(Setting).where(Setting.school_id == principal.school_id, Setting.key == key))).scalar_one_or_none()
    if row:
        row.value = body.value
        row.updated_by = principal.user.id
    else:
        row = Setting(school_id=principal.school_id, key=key, value=body.value, updated_by=principal.user.id)
        db.add(row)
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="setting.update",
        entity_type="setting",
        changes={"key": key, "value": body.value},
    )
    await db.commit()
    return {"key": key, "value": body.value}


@router.get("/audit-logs")
async def list_audit_logs(
    action: str | None = None,
    entity_type: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    principal: Principal = Depends(require_permission("audit.view")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(AuditLog).where(AuditLog.school_id == principal.school_id)
    if action:
        stmt = stmt.where(AuditLog.action.ilike(f"%{action}%"))
    if entity_type:
        stmt = stmt.where(AuditLog.entity_type == entity_type)

    total = (await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
    rows = (await db.execute(stmt.order_by(AuditLog.occurred_at.desc()).offset((page - 1) * page_size).limit(page_size))).scalars().all()
    return {
        "items": [
            {
                "id": l.id,
                "occurred_at": l.occurred_at.isoformat(),
                "actor_name": l.actor_name,
                "actor_roles": l.actor_roles,
                "action": l.action,
                "entity_type": l.entity_type,
                "entity_id": str(l.entity_id) if l.entity_id else None,
                "changes": l.changes,
                "reason": l.reason,
                "ip_address": l.ip_address,
                "outcome": l.outcome,
            }
            for l in rows
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/system/health")
async def system_health(
    principal: Principal = Depends(require_permission("settings.view", "audit.view")),
    db: AsyncSession = Depends(get_db),
):
    redis_status = "DEGRADED"
    try:
        r = aioredis.from_url(settings.REDIS_URL, socket_connect_timeout=1)
        await r.ping()
        await r.aclose()
        redis_status = "UP"
    except Exception:
        redis_status = "DEGRADED"

    minio_status = check_minio_health()
    backup_files = sorted(glob.glob(os.path.join(settings.BACKUP_DIR, "*.dump.gz")))
    pg_backup_status = "UP" if backup_files else "PENDING"

    counts = {
        "users": (await db.execute(select(func.count()).select_from(User))).scalar_one(),
        "students": (await db.execute(select(func.count()).select_from(Student))).scalar_one(),
        "staff": (await db.execute(select(func.count()).select_from(Staff))).scalar_one(),
        "classes": (await db.execute(select(func.count()).select_from(SchoolClass))).scalar_one(),
        "invoices": (await db.execute(select(func.count()).select_from(Invoice))).scalar_one(),
        "payments": (await db.execute(select(func.count()).select_from(Payment))).scalar_one(),
        "audit_logs": (await db.execute(select(func.count()).select_from(AuditLog))).scalar_one(),
    }
    seqs = (await db.execute(select(NumberingSequence).where(NumberingSequence.school_id == principal.school_id))).scalars().all()
    return {
        "status": "HEALTHY",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "integrations": {
            "POSTGRES": "UP",
            "REDIS": redis_status,
            "MINIO": minio_status,
            "PG_BACKUP": pg_backup_status,
        },
        "latest_backup": os.path.basename(backup_files[-1]) if backup_files else None,
        "backup_count": len(backup_files),
        "counts": counts,
        "sequences": [{"key": s.sequence_key, "period": s.period_key, "next_value": s.next_value, "pattern": s.pattern} for s in seqs],
    }


@router.get("/system/backup/export")
async def export_backup_metadata(
    principal: Principal = Depends(require_permission("settings.manage")),
):
    backup_files = sorted(glob.glob(os.path.join(settings.BACKUP_DIR, "*.dump.gz")))
    return {
        "backup_dir": settings.BACKUP_DIR,
        "files": [
            {"name": os.path.basename(f), "size_bytes": os.path.getsize(f)}
            for f in backup_files[-10:]
        ],
    }


@router.post("/attachments/upload", status_code=201)
async def upload_attachment(
    file: UploadFile = File(...),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    raw = await file.read()
    meta = validate_and_store_file(file.filename or "file.pdf", file.content_type or "application/octet-stream", raw)
    sf = StoredFile(school_id=principal.school_id, uploaded_by=principal.user.id, **meta)
    db.add(sf)
    await db.commit()
    return {"id": str(sf.id), "original_name": sf.original_name, "content_type": sf.content_type, "size_bytes": sf.size_bytes, "sha256": sf.sha256}


@router.get("/attachments/{file_id}/presigned")
async def get_attachment_presigned(
    file_id: uuid.UUID,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    sf = await db.get(StoredFile, file_id)
    if not sf or sf.school_id != principal.school_id:
        not_found("Attachment")
    url = generate_presigned_url(sf.storage_key, expires_seconds=900)
    return {"id": str(sf.id), "url": url, "expires_seconds": 900}


@router.get("/attachments/{file_id}/download")
async def download_attachment(
    file_id: uuid.UUID,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    sf = await db.get(StoredFile, file_id)
    if not sf or sf.school_id != principal.school_id:
        not_found("Attachment")
    data = read_stored_file(sf.storage_key)
    if data is None:
        not_found("Stored file content")
    return Response(
        content=data,
        media_type=sf.content_type,
        headers={"Content-Disposition": f'attachment; filename="{sf.original_name}"'},
    )
