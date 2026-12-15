import uuid
from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_current_principal, require_permission
from app.core.exceptions import conflict, not_found
from app.core.security import generate_verification_code, sanitize_html
from app.models.comms import Announcement, AnnouncementAudience, IssuedDocument, Notification
from app.models.iam import School
from app.models.student import Student
from app.services.domain_service import next_document_number, write_audit_log
from app.services.pdf_service import build_certificate_pdf

router = APIRouter(tags=["Communications, Notifications & Certificates"])


class AnnouncementCreate(BaseModel):
    title_en: str
    title_km: str | None = None
    body_en: str
    body_km: str | None = None
    priority: str = "NORMAL"
    audience_type: str = "ALL"
    publish_now: bool = True


class IssueDocumentIn(BaseModel):
    student_id: uuid.UUID
    document_type: str = "ENROLMENT_CERT"
    language: str = "en"


class RevokeDocIn(BaseModel):
    reason: str


@router.get("/announcements")
async def list_announcements(
    principal: Principal = Depends(require_permission("announcement.view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(select(Announcement).where(Announcement.school_id == principal.school_id).order_by(Announcement.created_at.desc()).limit(50))
    ).scalars().all()
    return [
        {
            "id": str(a.id),
            "title_en": a.title_en,
            "title_km": a.title_km,
            "body_en": a.body_en,
            "body_km": a.body_km,
            "priority": a.priority,
            "status": a.status,
            "publish_at": a.publish_at.isoformat() if a.publish_at else None,
            "created_at": a.created_at.isoformat(),
        }
        for a in rows
    ]


@router.post("/announcements", status_code=201)
async def create_announcement(
    body: AnnouncementCreate,
    principal: Principal = Depends(require_permission("announcement.create")),
    db: AsyncSession = Depends(get_db),
):
    status = "PUBLISHED" if body.publish_now and principal.has_permission("announcement.publish") else "DRAFT"
    ann = Announcement(
        school_id=principal.school_id,
        title_en=body.title_en.strip(),
        title_km=body.title_km,
        body_en=sanitize_html(body.body_en),
        body_km=sanitize_html(body.body_km) if body.body_km else None,
        priority=body.priority,
        status=status,
        publish_at=datetime.now(timezone.utc) if status == "PUBLISHED" else None,
        author_id=principal.user.id,
    )
    db.add(ann)
    await db.flush()
    db.add(AnnouncementAudience(announcement_id=ann.id, audience_type=body.audience_type))
    await db.commit()
    return {"id": str(ann.id), "status": ann.status}


@router.get("/notifications")
async def list_notifications(
    unread: bool = False,
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Notification).where(Notification.recipient_user_id == principal.user.id)
    if unread:
        stmt = stmt.where(Notification.read_at.is_(None))
    rows = (await db.execute(stmt.order_by(Notification.created_at.desc()).limit(30))).scalars().all()
    return [
        {
            "id": str(n.id),
            "event_type": n.event_type,
            "title": n.title,
            "body": n.body,
            "link_path": n.link_path,
            "created_at": n.created_at.isoformat(),
            "read_at": n.read_at.isoformat() if n.read_at else None,
        }
        for n in rows
    ]


@router.post("/notifications/read-all")
async def mark_all_notifications_read(
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    await db.execute(
        update(Notification)
        .where(Notification.recipient_user_id == principal.user.id, Notification.read_at.is_(None))
        .values(read_at=now)
    )
    await db.commit()
    return {"status": "ok"}


@router.get("/issued-documents")
async def list_issued_documents(
    principal: Principal = Depends(require_permission("document.register.view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (
        await db.execute(
            select(IssuedDocument, Student)
            .join(Student, Student.id == IssuedDocument.student_id)
            .where(IssuedDocument.school_id == principal.school_id)
            .order_by(IssuedDocument.issued_at.desc())
        )
    ).all()
    return [
        {
            "id": str(d.id),
            "serial_number": d.serial_number,
            "document_type": d.document_type,
            "student_id": str(stu.id),
            "student_name": f"{stu.first_name_en} {stu.last_name_en}",
            "student_number": stu.student_number,
            "verification_code": d.verification_code,
            "status": d.status,
            "issued_at": d.issued_at.isoformat(),
        }
        for d, stu in rows
    ]


@router.post("/issued-documents", status_code=201)
async def issue_document(
    body: IssueDocumentIn,
    principal: Principal = Depends(require_permission("document.issue")),
    db: AsyncSession = Depends(get_db),
):
    stu = await db.get(Student, body.student_id)
    if not stu or stu.school_id != principal.school_id:
        not_found("Student")

    serial = await next_document_number(db, principal.school_id, "CERTIFICATE")
    ver_code = generate_verification_code(serial)
    doc = IssuedDocument(
        school_id=principal.school_id,
        serial_number=serial,
        document_type=body.document_type,
        student_id=stu.id,
        source_ref={"language": body.language},
        verification_code=ver_code,
        status="VALID",
        issued_by=principal.user.id,
    )
    db.add(doc)
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="document.issue",
        entity_type="issued_document",
        entity_id=doc.id,
        changes={"serial_number": serial, "document_type": body.document_type},
    )
    await db.commit()
    return {"id": str(doc.id), "serial_number": doc.serial_number, "verification_code": doc.verification_code, "status": doc.status}


@router.get("/issued-documents/{doc_id}/file")
async def download_issued_document(
    doc_id: uuid.UUID,
    locale: str = "en",
    principal: Principal = Depends(require_permission("document.register.view")),
    db: AsyncSession = Depends(get_db),
):
    doc = await db.get(IssuedDocument, doc_id)
    if not doc or doc.school_id != principal.school_id:
        not_found("IssuedDocument")
    stu = await db.get(Student, doc.student_id)
    school = await db.get(School, principal.school_id)
    pdf_bytes = build_certificate_pdf(
        school_name=school.name_en if school else "BMC International School",
        document_type=doc.document_type,
        serial_number=doc.serial_number,
        verification_code=doc.verification_code,
        student_name=f"{stu.first_name_en} {stu.last_name_en}" if stu else "-",
        student_number=stu.student_number if stu else "-",
        issued_date=doc.issued_at.strftime("%Y-%m-%d"),
        locale=locale,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{doc.serial_number}-{locale}.pdf"'},
    )


@router.post("/issued-documents/{doc_id}/revoke")
async def revoke_issued_document(
    doc_id: uuid.UUID,
    body: RevokeDocIn,
    principal: Principal = Depends(require_permission("document.revoke")),
    db: AsyncSession = Depends(get_db),
):
    doc = await db.get(IssuedDocument, doc_id)
    if not doc or doc.school_id != principal.school_id:
        not_found("IssuedDocument")
    if doc.status == "REVOKED":
        conflict("ALREADY_REVOKED", "Document is already revoked")
    doc.status = "REVOKED"
    doc.revocation_reason = body.reason
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="document.revoke",
        entity_type="issued_document",
        entity_id=doc.id,
        reason=body.reason,
    )
    await db.commit()
    return {"id": str(doc.id), "status": doc.status}
