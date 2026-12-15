import uuid
from datetime import date

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import not_found
from app.core.security import normalize_khmer_nfc
from app.models.academic import AcademicYear, CalendarEvent, GradeLevel, SchoolClass, Subject
from app.models.comms import Announcement, IssuedDocument
from app.models.finance import FeeItem, FeeStructure
from app.models.iam import School
from app.models.student import Admission, Student
from app.services.domain_service import next_document_number

router = APIRouter(prefix="/public", tags=["Public Storefront & Verification"])


class PublicAdmissionIn(BaseModel):
    grade_level_id: uuid.UUID
    first_name_en: str
    last_name_en: str
    first_name_km: str | None = None
    last_name_km: str | None = None
    date_of_birth: date
    gender: str
    previous_school: str | None = None
    guardian_name: str
    guardian_phone: str
    guardian_email: str | None = None
    relationship: str = "FATHER"


@router.get("/storefront")
async def get_public_storefront(db: AsyncSession = Depends(get_db)):
    """Zero-PII live aggregation from Admin master data powering frontend-web."""
    school = (await db.execute(select(School).where(School.is_active.is_(True)).order_by(School.created_at))).scalars().first()
    if not school:
        return {"school": None, "programs": [], "announcements": [], "calendar": [], "fee_highlights": [], "stats": {}}

    ay = (
        await db.execute(select(AcademicYear).where(AcademicYear.school_id == school.id, AcademicYear.is_current.is_(True)))
    ).scalar_one_or_none()

    grades = (await db.execute(select(GradeLevel).where(GradeLevel.school_id == school.id, GradeLevel.is_active.is_(True)).order_by(GradeLevel.sequence))).scalars().all()
    subjects = (await db.execute(select(Subject).where(Subject.school_id == school.id, Subject.is_active.is_(True)).order_by(Subject.code))).scalars().all()
    announcements = (
        await db.execute(
            select(Announcement)
            .where(Announcement.school_id == school.id, Announcement.status == "PUBLISHED")
            .order_by(Announcement.publish_at.desc())
            .limit(6)
        )
    ).scalars().all()
    events = (
        await db.execute(
            select(CalendarEvent)
            .where(CalendarEvent.school_id == school.id, CalendarEvent.visibility == "ALL")
            .order_by(CalendarEvent.start_date.asc())
            .limit(8)
        )
    ).scalars().all()

    fee_structs = (
        await db.execute(select(FeeStructure).where(FeeStructure.school_id == school.id, FeeStructure.status == "ACTIVE"))
    ).scalars().all()
    fee_highlights = []
    for fs in fee_structs:
        items = (await db.execute(select(FeeItem).where(FeeItem.fee_structure_id == fs.id))).scalars().all()
        for it in items:
            fee_highlights.append({
                "structure": fs.name,
                "description": it.description,
                "amount": float(it.amount),
                "currency": it.currency,
                "billing_frequency": it.billing_frequency,
            })

    student_count = (await db.execute(select(func.count()).where(Student.school_id == school.id, Student.status == "ENROLLED"))).scalar_one()
    class_count = (await db.execute(select(func.count()).where(SchoolClass.school_id == school.id, SchoolClass.is_active.is_(True)))).scalar_one()

    return {
        "school": {
            "id": str(school.id),
            "code": school.code,
            "name_en": school.name_en,
            "name_km": school.name_km,
            "name_zh": school.name_zh,
            "address": school.address,
            "phone": school.phone,
            "email": school.email,
            "website": school.website,
            "default_currency": school.default_currency,
        },
        "academic_year": {"id": str(ay.id), "name": ay.name, "start_date": str(ay.start_date), "end_date": str(ay.end_date)} if ay else None,
        "programs": [
            {"id": str(g.id), "code": g.code, "name_en": g.name_en, "name_km": g.name_km, "stage": g.stage}
            for g in grades
        ],
        "subjects": [{"code": s.code, "name_en": s.name_en, "name_km": s.name_km, "type": s.subject_type} for s in subjects],
        "announcements": [
            {
                "id": str(a.id),
                "title_en": a.title_en,
                "title_km": a.title_km,
                "body_en": a.body_en,
                "body_km": a.body_km,
                "priority": a.priority,
                "publish_at": a.publish_at.isoformat() if a.publish_at else None,
            }
            for a in announcements
        ],
        "calendar": [
            {"id": str(e.id), "title_en": e.title_en, "title_km": e.title_km, "start_date": str(e.start_date), "end_date": str(e.end_date), "event_type": e.event_type}
            for e in events
        ],
        "fee_highlights": fee_highlights,
        "stats": {
            "enrolled_students": student_count,
            "active_classes": class_count,
            "grade_levels": len(grades),
            "subjects_offered": len(subjects),
        },
    }


@router.post("/admissions", status_code=201)
async def submit_public_admission(body: PublicAdmissionIn, db: AsyncSession = Depends(get_db)):
    school = (await db.execute(select(School).where(School.is_active.is_(True)).order_by(School.created_at))).scalars().first()
    if not school:
        not_found("School")
    ay = (
        await db.execute(select(AcademicYear).where(AcademicYear.school_id == school.id, AcademicYear.is_current.is_(True)))
    ).scalar_one_or_none()
    if not ay:
        not_found("AcademicYear")

    app_no = await next_document_number(db, school.id, "ADMISSION")
    adm = Admission(
        school_id=school.id,
        application_number=app_no,
        academic_year_id=ay.id,
        grade_level_id=body.grade_level_id,
        first_name_en=body.first_name_en.strip(),
        last_name_en=body.last_name_en.strip(),
        first_name_km=normalize_khmer_nfc(body.first_name_km),
        last_name_km=normalize_khmer_nfc(body.last_name_km),
        date_of_birth=body.date_of_birth,
        gender=body.gender,
        previous_school=body.previous_school,
        guardian_details={
            "full_name_en": body.guardian_name.strip(),
            "phone_primary": body.guardian_phone.strip(),
            "email": body.guardian_email,
            "relationship": body.relationship,
        },
        status="SUBMITTED",
    )
    db.add(adm)
    await db.commit()
    return {"id": str(adm.id), "application_number": adm.application_number, "status": adm.status}


@router.get("/verify/{verification_code}")
async def verify_issued_document(verification_code: str, db: AsyncSession = Depends(get_db)):
    doc = (
        await db.execute(select(IssuedDocument).where(IssuedDocument.verification_code == verification_code.strip()))
    ).scalar_one_or_none()
    if not doc:
        not_found("Document")
    return {
        "serial_number": doc.serial_number,
        "document_type": doc.document_type,
        "issued_at": doc.issued_at.strftime("%Y-%m-%d"),
        "status": doc.status,
        "valid": doc.status == "VALID",
    }
