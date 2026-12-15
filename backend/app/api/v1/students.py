import uuid
from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from pydantic import BaseModel
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_scoped_student_ids, require_permission
from app.core.exceptions import conflict, not_found, unprocessable
from app.core.security import normalize_khmer_nfc
from app.models.academic import AcademicYear, Enrollment, SchoolClass
from app.models.iam import Setting, StoredFile
from app.models.student import Admission, Guardian, Student, StudentDocument, StudentGuardian
from app.services.domain_service import next_document_number, write_audit_log
from app.services.storage_service import validate_and_store_file

router = APIRouter(tags=["Students, Guardians, Admissions & Enrollments"])


class GuardianInline(BaseModel):
    guardian_id: uuid.UUID | None = None
    full_name_en: str | None = None
    full_name_km: str | None = None
    phone_primary: str | None = None
    email: str | None = None
    relationship: str = "FATHER"
    is_primary_contact: bool = False
    is_emergency_contact: bool = True
    is_financially_responsible: bool = True
    portal_access: bool = True


class StudentCreate(BaseModel):
    first_name_en: str
    last_name_en: str
    first_name_km: str | None = None
    last_name_km: str | None = None
    date_of_birth: date
    gender: str
    nationality: str | None = "Cambodian"
    address: str | None = None
    medical_notes: str | None = None
    special_needs_notes: str | None = None
    custody_notes: str | None = None
    guardians: list[GuardianInline] = []
    duplicate_override_reason: str | None = None


class StudentPatch(BaseModel):
    student_number: str | None = None  # rejected if passed (BR-STU-001 / TST-005)
    first_name_en: str | None = None
    last_name_en: str | None = None
    first_name_km: str | None = None
    last_name_km: str | None = None
    address: str | None = None
    medical_notes: str | None = None
    special_needs_notes: str | None = None
    custody_notes: str | None = None
    row_version: int | None = None


class LifecycleRequest(BaseModel):
    effective_date: date
    reason: str
    type: str = "WITHDRAWN"  # WITHDRAWN or TRANSFERRED_OUT


class GuardianCreate(BaseModel):
    full_name_en: str
    full_name_km: str | None = None
    phone_primary: str
    phone_secondary: str | None = None
    email: str | None = None
    address: str | None = None
    occupation: str | None = None
    preferred_language: str = "en"


class LinkUpdate(BaseModel):
    portal_access: bool | None = None
    is_primary_contact: bool | None = None
    valid_to: date | None = None


class AdmissionCreate(BaseModel):
    academic_year_id: uuid.UUID
    grade_level_id: uuid.UUID
    first_name_en: str
    last_name_en: str
    first_name_km: str | None = None
    last_name_km: str | None = None
    date_of_birth: date
    gender: str
    previous_school: str | None = None
    guardian_details: dict = {}


class AdmissionDecision(BaseModel):
    decision: str  # ACCEPTED, WAITLISTED, REJECTED, UNDER_REVIEW
    reason: str = ""


class EnrollmentCreate(BaseModel):
    student_id: uuid.UUID
    class_id: uuid.UUID
    start_date: date
    capacity_override_reason: str | None = None


class EnrollmentTransfer(BaseModel):
    target_class_id: uuid.UUID
    effective_date: date
    reason: str


def _serialize_student(s: Student, include_sensitive: bool) -> dict:
    data = {
        "id": str(s.id),
        "student_number": s.student_number,
        "first_name_en": s.first_name_en,
        "last_name_en": s.last_name_en,
        "first_name_km": s.first_name_km,
        "last_name_km": s.last_name_km,
        "date_of_birth": str(s.date_of_birth),
        "gender": s.gender,
        "nationality": s.nationality,
        "address": s.address,
        "status": s.status,
        "photo_file_id": str(s.photo_file_id) if s.photo_file_id else None,
        "row_version": s.row_version,
    }
    if include_sensitive:
        data["medical_notes"] = s.medical_notes
        data["special_needs_notes"] = s.special_needs_notes
        data["custody_notes"] = s.custody_notes
    return data


@router.get("/students")
async def list_students(
    q: str | None = None,
    status: str | None = None,
    class_id: uuid.UUID | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    principal: Principal = Depends(require_permission("student.view")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Student).where(Student.school_id == principal.school_id)
    scoped_ids = await get_scoped_student_ids(db, principal)
    if scoped_ids is not None:
        if not scoped_ids:
            return {"items": [], "total": 0, "page": page, "page_size": page_size}
        stmt = stmt.where(Student.id.in_(scoped_ids))

    if status:
        stmt = stmt.where(Student.status == status)
    if class_id:
        enr_ids = (await db.execute(select(Enrollment.student_id).where(Enrollment.class_id == class_id, Enrollment.status == "ACTIVE"))).scalars().all()
        stmt = stmt.where(Student.id.in_(enr_ids or [uuid.uuid4()]))
    if q:
        q_norm = normalize_khmer_nfc(q) or q
        like = f"%{q_norm}%"
        stmt = stmt.where(
            or_(
                Student.student_number.ilike(like),
                Student.first_name_en.ilike(like),
                Student.last_name_en.ilike(like),
                Student.first_name_km.ilike(like),
                Student.last_name_km.ilike(like),
            )
        )

    total = (await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
    rows = (await db.execute(stmt.order_by(Student.created_at.desc()).offset((page - 1) * page_size).limit(page_size))).scalars().all()
    include_sensitive = principal.has_permission("student.sensitive.view")
    return {
        "items": [_serialize_student(s, include_sensitive) for s in rows],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.post("/students", status_code=201)
async def create_student(
    body: StudentCreate,
    principal: Principal = Depends(require_permission("student.create")),
    db: AsyncSession = Depends(get_db),
):
    # BR-STU-005 / TST-002: At least one active guardian marked as primary contact
    if not body.guardians or not any(g.is_primary_contact for g in body.guardians):
        unprocessable(
            "BUSINESS_RULE_VIOLATION",
            "BR-STU-005: At least one guardian must be marked as primary contact",
        )

    # FR-STU-009 / TST-003: Duplicate detection
    dup = (
        await db.execute(
            select(Student).where(
                Student.school_id == principal.school_id,
                func.lower(Student.first_name_en) == body.first_name_en.strip().lower(),
                func.lower(Student.last_name_en) == body.last_name_en.strip().lower(),
                Student.date_of_birth == body.date_of_birth,
            )
        )
    ).scalars().all()
    if dup and not body.duplicate_override_reason:
        conflict(
            "POSSIBLE_DUPLICATE",
            "A student with matching name and date of birth already exists. Supply duplicate_override_reason to proceed.",
            details=[{"id": str(d.id), "student_number": d.student_number} for d in dup],
        )

    s_num = await next_document_number(db, principal.school_id, "STUDENT")
    stu = Student(
        school_id=principal.school_id,
        student_number=s_num,
        first_name_en=body.first_name_en.strip(),
        last_name_en=body.last_name_en.strip(),
        first_name_km=normalize_khmer_nfc(body.first_name_km),
        last_name_km=normalize_khmer_nfc(body.last_name_km),
        date_of_birth=body.date_of_birth,
        gender=body.gender,
        nationality=body.nationality,
        address=body.address,
        status="REGISTERED",
        medical_notes=body.medical_notes,
        special_needs_notes=body.special_needs_notes,
        custody_notes=body.custody_notes,
        status_changed_at=date.today(),
    )
    db.add(stu)
    await db.flush()

    for g_in in body.guardians:
        if g_in.guardian_id:
            gid = g_in.guardian_id
        else:
            g_obj = Guardian(
                school_id=principal.school_id,
                full_name_en=(g_in.full_name_en or "Guardian").strip(),
                full_name_km=normalize_khmer_nfc(g_in.full_name_km),
                phone_primary=(g_in.phone_primary or "+855 00 000 000").strip(),
                email=g_in.email,
            )
            db.add(g_obj)
            await db.flush()
            gid = g_obj.id

        db.add(
            StudentGuardian(
                student_id=stu.id,
                guardian_id=gid,
                relationship=g_in.relationship,
                is_primary_contact=g_in.is_primary_contact,
                is_emergency_contact=g_in.is_emergency_contact,
                is_financially_responsible=g_in.is_financially_responsible,
                portal_access=g_in.portal_access,
                valid_from=date.today(),
            )
        )

    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="student.create",
        entity_type="student",
        entity_id=stu.id,
        changes={"student_number": stu.student_number},
        reason=body.duplicate_override_reason,
    )
    await db.commit()
    return _serialize_student(stu, principal.has_permission("student.sensitive.view"))


@router.get("/students/{student_id}")
async def get_student(
    student_id: uuid.UUID,
    principal: Principal = Depends(require_permission("student.view")),
    db: AsyncSession = Depends(get_db),
):
    scoped_ids = await get_scoped_student_ids(db, principal)
    if scoped_ids is not None and student_id not in scoped_ids:
        not_found("Student")

    stu = await db.get(Student, student_id)
    if not stu or stu.school_id != principal.school_id:
        not_found("Student")

    include_sensitive = principal.has_permission("student.sensitive.view")
    data = _serialize_student(stu, include_sensitive)

    enrs = (
        await db.execute(
            select(Enrollment, SchoolClass)
            .join(SchoolClass, SchoolClass.id == Enrollment.class_id)
            .where(Enrollment.student_id == stu.id)
            .order_by(Enrollment.start_date.desc())
        )
    ).all()
    data["enrollments"] = [
        {"id": str(e.id), "class_id": str(c.id), "class_name": c.name, "status": e.status, "start_date": str(e.start_date), "end_date": str(e.end_date) if e.end_date else None}
        for e, c in enrs
    ]

    g_links = (
        await db.execute(
            select(StudentGuardian, Guardian)
            .join(Guardian, Guardian.id == StudentGuardian.guardian_id)
            .where(StudentGuardian.student_id == stu.id, StudentGuardian.valid_to.is_(None))
        )
    ).all()
    data["guardians"] = [
        {
            "link_id": str(sg.id),
            "guardian_id": str(g.id),
            "full_name_en": g.full_name_en,
            "full_name_km": g.full_name_km,
            "phone_primary": g.phone_primary,
            "relationship": sg.relationship,
            "is_primary_contact": sg.is_primary_contact,
            "portal_access": sg.portal_access,
        }
        for sg, g in g_links
    ]
    return data


@router.patch("/students/{student_id}")
async def patch_student(
    student_id: uuid.UUID,
    body: StudentPatch,
    principal: Principal = Depends(require_permission("student.edit")),
    db: AsyncSession = Depends(get_db),
):
    stu = await db.get(Student, student_id)
    if not stu or stu.school_id != principal.school_id:
        not_found("Student")

    # BR-STU-001 / TST-005: student_number is immutable
    if body.student_number is not None and body.student_number != stu.student_number:
        unprocessable("IMMUTABLE_FIELD", "student_number is immutable and cannot be modified (BR-STU-001)")

    if body.row_version is not None and body.row_version != stu.row_version:
        conflict("STALE_VERSION", "Student record was modified by another user")

    if body.first_name_en is not None:
        stu.first_name_en = body.first_name_en.strip()
    if body.last_name_en is not None:
        stu.last_name_en = body.last_name_en.strip()
    if body.first_name_km is not None:
        stu.first_name_km = normalize_khmer_nfc(body.first_name_km)
    if body.last_name_km is not None:
        stu.last_name_km = normalize_khmer_nfc(body.last_name_km)
    if body.address is not None:
        stu.address = body.address
    if principal.has_permission("student.sensitive.edit"):
        if body.medical_notes is not None:
            stu.medical_notes = body.medical_notes
        if body.special_needs_notes is not None:
            stu.special_needs_notes = body.special_needs_notes
        if body.custody_notes is not None:
            stu.custody_notes = body.custody_notes

    stu.row_version += 1
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="student.update",
        entity_type="student",
        entity_id=stu.id,
    )
    await db.commit()
    return _serialize_student(stu, principal.has_permission("student.sensitive.view"))


@router.post("/students/{student_id}/withdraw")
async def withdraw_student(
    student_id: uuid.UUID,
    body: LifecycleRequest,
    principal: Principal = Depends(require_permission("student.lifecycle")),
    db: AsyncSession = Depends(get_db),
):
    stu = await db.get(Student, student_id)
    if not stu or stu.school_id != principal.school_id:
        not_found("Student")

    active_enr = (
        await db.execute(select(Enrollment).where(Enrollment.student_id == stu.id, Enrollment.status == "ACTIVE"))
    ).scalar_one_or_none()
    if not active_enr:
        unprocessable("NO_ACTIVE_ENROLLMENT", "Student has no active enrollment to withdraw")

    active_enr.status = "WITHDRAWN"
    active_enr.end_date = body.effective_date
    active_enr.change_reason = body.reason
    stu.status = body.type if body.type in ("WITHDRAWN", "TRANSFERRED_OUT") else "WITHDRAWN"
    stu.status_changed_at = body.effective_date

    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="student.withdraw",
        entity_type="student",
        entity_id=stu.id,
        reason=body.reason,
    )
    await db.commit()
    return {"id": str(stu.id), "status": stu.status}


@router.post("/students/{student_id}/documents", status_code=201)
async def upload_student_document(
    student_id: uuid.UUID,
    document_type: str = Form("BIRTH_CERTIFICATE"),
    description: str = Form(""),
    is_sensitive: bool = Form(False),
    file: UploadFile = File(...),
    principal: Principal = Depends(require_permission("student.documents.manage")),
    db: AsyncSession = Depends(get_db),
):
    stu = await db.get(Student, student_id)
    if not stu or stu.school_id != principal.school_id:
        not_found("Student")

    raw = await file.read()
    meta = validate_and_store_file(file.filename or "upload.pdf", file.content_type or "application/pdf", raw)
    sf = StoredFile(school_id=principal.school_id, uploaded_by=principal.user.id, **meta)
    db.add(sf)
    await db.flush()

    doc = StudentDocument(
        student_id=stu.id,
        file_id=sf.id,
        document_type=document_type,
        description=description,
        is_sensitive=is_sensitive,
    )
    db.add(doc)
    await db.commit()
    return {"id": str(doc.id), "file_id": str(sf.id), "document_type": doc.document_type, "original_name": sf.original_name}


@router.get("/guardians")
async def list_guardians(
    principal: Principal = Depends(require_permission("guardian.view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(select(Guardian).where(Guardian.school_id == principal.school_id).order_by(Guardian.full_name_en))).scalars().all()
    return [
        {"id": str(g.id), "full_name_en": g.full_name_en, "full_name_km": g.full_name_km, "phone_primary": g.phone_primary, "email": g.email, "occupation": g.occupation}
        for g in rows
    ]


@router.post("/guardians", status_code=201)
async def create_guardian(
    body: GuardianCreate,
    principal: Principal = Depends(require_permission("guardian.manage")),
    db: AsyncSession = Depends(get_db),
):
    g = Guardian(
        school_id=principal.school_id,
        full_name_en=body.full_name_en.strip(),
        full_name_km=normalize_khmer_nfc(body.full_name_km),
        phone_primary=body.phone_primary.strip(),
        phone_secondary=body.phone_secondary,
        email=body.email,
        address=body.address,
        occupation=body.occupation,
        preferred_language=body.preferred_language,
    )
    db.add(g)
    await db.commit()
    return {"id": str(g.id), "full_name_en": g.full_name_en, "phone_primary": g.phone_primary}


@router.patch("/student-guardians/{link_id}")
async def update_student_guardian_link(
    link_id: uuid.UUID,
    body: LinkUpdate,
    principal: Principal = Depends(require_permission("guardian.manage")),
    db: AsyncSession = Depends(get_db),
):
    link = await db.get(StudentGuardian, link_id)
    if not link:
        not_found("StudentGuardian")
    if body.portal_access is not None:
        link.portal_access = body.portal_access
    if body.is_primary_contact is not None:
        link.is_primary_contact = body.is_primary_contact
    if body.valid_to is not None:
        link.valid_to = body.valid_to
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="guardian.link.update",
        entity_type="student_guardian",
        entity_id=link.id,
        changes={"portal_access": link.portal_access},
    )
    await db.commit()
    return {"id": str(link.id), "portal_access": link.portal_access, "is_primary_contact": link.is_primary_contact}


@router.get("/admissions")
async def list_admissions(
    status: str | None = None,
    principal: Principal = Depends(require_permission("admission.view")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Admission).where(Admission.school_id == principal.school_id)
    if status:
        stmt = stmt.where(Admission.status == status)
    rows = (await db.execute(stmt.order_by(Admission.created_at.desc()))).scalars().all()
    return [
        {
            "id": str(a.id),
            "application_number": a.application_number,
            "first_name_en": a.first_name_en,
            "last_name_en": a.last_name_en,
            "first_name_km": a.first_name_km,
            "last_name_km": a.last_name_km,
            "date_of_birth": str(a.date_of_birth),
            "gender": a.gender,
            "previous_school": a.previous_school,
            "guardian_details": a.guardian_details,
            "status": a.status,
            "decision_reason": a.decision_reason,
            "created_at": a.created_at.isoformat(),
        }
        for a in rows
    ]


@router.post("/admissions", status_code=201)
async def create_admission(
    body: AdmissionCreate,
    principal: Principal = Depends(require_permission("admission.manage")),
    db: AsyncSession = Depends(get_db),
):
    app_no = await next_document_number(db, principal.school_id, "ADMISSION")
    adm = Admission(
        school_id=principal.school_id,
        application_number=app_no,
        academic_year_id=body.academic_year_id,
        grade_level_id=body.grade_level_id,
        first_name_en=body.first_name_en.strip(),
        last_name_en=body.last_name_en.strip(),
        first_name_km=normalize_khmer_nfc(body.first_name_km),
        last_name_km=normalize_khmer_nfc(body.last_name_km),
        date_of_birth=body.date_of_birth,
        gender=body.gender,
        previous_school=body.previous_school,
        guardian_details=body.guardian_details,
        status="SUBMITTED",
    )
    db.add(adm)
    await db.commit()
    return {"id": str(adm.id), "application_number": adm.application_number, "status": adm.status}


@router.post("/admissions/{admission_id}/decision")
async def decide_admission(
    admission_id: uuid.UUID,
    body: AdmissionDecision,
    principal: Principal = Depends(require_permission("admission.decide")),
    db: AsyncSession = Depends(get_db),
):
    adm = await db.get(Admission, admission_id)
    if not adm or adm.school_id != principal.school_id:
        not_found("Admission")
    if adm.status == "CONVERTED":
        conflict("INVALID_STATE", "Application has already been converted to a student")
    adm.status = body.decision
    adm.decision_reason = body.reason
    adm.decided_by = principal.user.id
    adm.decided_at = datetime.now(timezone.utc)
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="admission.decision",
        entity_type="admission",
        entity_id=adm.id,
        changes={"decision": body.decision},
        reason=body.reason,
    )
    await db.commit()
    return {"id": str(adm.id), "status": adm.status}


@router.post("/admissions/{admission_id}/convert", status_code=201)
async def convert_admission(
    admission_id: uuid.UUID,
    principal: Principal = Depends(require_permission("student.create")),
    db: AsyncSession = Depends(get_db),
):
    adm = await db.get(Admission, admission_id)
    if not adm or adm.school_id != principal.school_id:
        not_found("Admission")
    if adm.status != "ACCEPTED":
        conflict("INVALID_STATE", "Only ACCEPTED applications can be converted to students")

    s_num = await next_document_number(db, principal.school_id, "STUDENT")
    stu = Student(
        school_id=principal.school_id,
        student_number=s_num,
        first_name_en=adm.first_name_en,
        last_name_en=adm.last_name_en,
        first_name_km=adm.first_name_km,
        last_name_km=adm.last_name_km,
        date_of_birth=adm.date_of_birth,
        gender=adm.gender,
        status="REGISTERED",
        admission_id=adm.id,
        status_changed_at=date.today(),
    )
    db.add(stu)
    await db.flush()

    gd = adm.guardian_details or {}
    g_obj = Guardian(
        school_id=principal.school_id,
        full_name_en=gd.get("full_name_en", f"Parent of {adm.first_name_en}"),
        phone_primary=gd.get("phone_primary", "+855 12 000 000"),
        email=gd.get("email"),
    )
    db.add(g_obj)
    await db.flush()
    db.add(
        StudentGuardian(
            student_id=stu.id,
            guardian_id=g_obj.id,
            relationship=gd.get("relationship", "FATHER"),
            is_primary_contact=True,
            is_emergency_contact=True,
            is_financially_responsible=True,
            portal_access=True,
            valid_from=date.today(),
        )
    )
    adm.status = "CONVERTED"
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="admission.convert",
        entity_type="student",
        entity_id=stu.id,
        changes={"admission_id": str(adm.id), "student_number": stu.student_number},
    )
    await db.commit()
    return {"id": str(stu.id), "student_number": stu.student_number, "status": stu.status}


@router.post("/enrollments", status_code=201)
async def create_enrollment(
    body: EnrollmentCreate,
    principal: Principal = Depends(require_permission("enrollment.manage")),
    db: AsyncSession = Depends(get_db),
):
    stu = await db.get(Student, body.student_id)
    cls = await db.get(SchoolClass, body.class_id)
    if not stu or not cls or stu.school_id != principal.school_id:
        not_found("Student or Class")

    ay = await db.get(AcademicYear, cls.academic_year_id)
    if not ay or ay.status != "OPEN":
        unprocessable("ACADEMIC_YEAR_NOT_OPEN", "Enrollments are only allowed in OPEN academic years (BR-STU-004)")

    # BR-STU-004 / TST-023: At most one active enrollment per academic year
    existing = (
        await db.execute(
            select(Enrollment).where(
                Enrollment.student_id == stu.id,
                Enrollment.academic_year_id == cls.academic_year_id,
                Enrollment.status == "ACTIVE",
            )
        )
    ).scalar_one_or_none()
    if existing:
        conflict("ACTIVE_ENROLLMENT_EXISTS", "Student already has an active enrollment in this academic year; use transfer instead (BR-STU-004)")

    # BR-ACA-004 / TST-021 / TST-022: Capacity check
    active_count = (
        await db.execute(select(func.count()).where(Enrollment.class_id == cls.id, Enrollment.status == "ACTIVE"))
    ).scalar_one()
    if cls.capacity and active_count >= cls.capacity:
        if not body.capacity_override_reason or not principal.has_permission("enrollment.override_capacity"):
            conflict("CAPACITY_EXCEEDED", f"Class {cls.name} is at full capacity ({cls.capacity})")

    enr = Enrollment(
        school_id=principal.school_id,
        student_id=stu.id,
        class_id=cls.id,
        academic_year_id=cls.academic_year_id,
        start_date=body.start_date,
        status="ACTIVE",
        capacity_override_reason=body.capacity_override_reason,
    )
    db.add(enr)
    stu.status = "ENROLLED"
    stu.status_changed_at = body.start_date
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="enrollment.create",
        entity_type="enrollment",
        entity_id=enr.id,
        changes={"student_id": str(stu.id), "class_id": str(cls.id)},
        reason=body.capacity_override_reason,
    )
    await db.commit()
    return {"id": str(enr.id), "student_id": str(stu.id), "class_id": str(cls.id), "status": enr.status}


@router.post("/enrollments/{enrollment_id}/transfer", status_code=201)
async def transfer_enrollment(
    enrollment_id: uuid.UUID,
    body: EnrollmentTransfer,
    principal: Principal = Depends(require_permission("enrollment.manage")),
    db: AsyncSession = Depends(get_db),
):
    old_enr = await db.get(Enrollment, enrollment_id)
    target_cls = await db.get(SchoolClass, body.target_class_id)
    if not old_enr or not target_cls or old_enr.school_id != principal.school_id:
        not_found("Enrollment or Target Class")
    if old_enr.status != "ACTIVE":
        conflict("INVALID_STATE", "Only ACTIVE enrollments can be transferred")

    # BR-STU-006 / TST-024: Transfer preserves historical records before effective_date
    old_enr.status = "TRANSFERRED"
    old_enr.end_date = body.effective_date - timedelta(days=1)
    old_enr.change_reason = body.reason

    new_enr = Enrollment(
        school_id=principal.school_id,
        student_id=old_enr.student_id,
        class_id=target_cls.id,
        academic_year_id=target_cls.academic_year_id,
        start_date=body.effective_date,
        status="ACTIVE",
        previous_enrollment_id=old_enr.id,
        change_reason=body.reason,
    )
    db.add(new_enr)
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="enrollment.transfer",
        entity_type="enrollment",
        entity_id=new_enr.id,
        changes={"from_class_id": str(old_enr.class_id), "to_class_id": str(target_cls.id)},
        reason=body.reason,
    )
    await db.commit()
    return {"id": str(new_enr.id), "previous_enrollment_id": str(old_enr.id), "status": new_enr.status}
