import uuid
from datetime import date, datetime, time, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_scoped_class_ids, require_permission
from app.core.exceptions import conflict, not_found, unprocessable
from app.models.academic import (
    AcademicYear,
    CalendarEvent,
    Classroom,
    ClassSubject,
    Enrollment,
    GradeLevel,
    LeaveRequest,
    SchoolClass,
    Staff,
    Subject,
    TeacherAssignment,
    Term,
    TimeSlot,
    TimetableEntry,
    TimetableVersion,
)
from app.services.domain_service import enforce_segregation_of_duties, next_document_number, write_audit_log

router = APIRouter(tags=["Academic Structure, Staff & Timetables"])


class AcademicYearCreate(BaseModel):
    name: str
    start_date: date
    end_date: date


class ClassCreate(BaseModel):
    academic_year_id: uuid.UUID
    grade_level_id: uuid.UUID
    name: str
    capacity: int = 40
    homeroom_staff_id: uuid.UUID | None = None


class SubjectCreate(BaseModel):
    code: str
    name_en: str
    name_km: str | None = None
    subject_type: str = "CORE"


class StaffCreate(BaseModel):
    first_name_en: str
    last_name_en: str
    first_name_km: str | None = None
    last_name_km: str | None = None
    gender: str = "FEMALE"
    phone: str | None = None
    email: str | None = None
    position: str
    department: str | None = None
    is_teaching_eligible: bool = True


class TimetableEntryCreate(BaseModel):
    class_id: uuid.UUID
    class_subject_id: uuid.UUID
    staff_id: uuid.UUID
    classroom_id: uuid.UUID | None = None
    time_slot_id: uuid.UUID
    override_reason: str | None = None


class LeaveRequestCreate(BaseModel):
    staff_id: uuid.UUID
    leave_type: str
    start_date: date
    end_date: date
    reason: str


class LeaveDecision(BaseModel):
    decision: str  # APPROVED, REJECTED


@router.get("/academic-years")
async def list_academic_years(
    principal: Principal = Depends(require_permission("academic.view")),
    db: AsyncSession = Depends(get_db),
):
    years = (await db.execute(select(AcademicYear).where(AcademicYear.school_id == principal.school_id).order_by(AcademicYear.start_date.desc()))).scalars().all()
    out = []
    for y in years:
        terms = (await db.execute(select(Term).where(Term.academic_year_id == y.id).order_by(Term.sequence))).scalars().all()
        out.append({
            "id": str(y.id),
            "name": y.name,
            "start_date": str(y.start_date),
            "end_date": str(y.end_date),
            "status": y.status,
            "is_current": y.is_current,
            "terms": [{"id": str(t.id), "name_en": t.name_en, "name_km": t.name_km, "sequence": t.sequence, "start_date": str(t.start_date), "end_date": str(t.end_date)} for t in terms],
        })
    return out


@router.post("/academic-years", status_code=201)
async def create_academic_year(
    body: AcademicYearCreate,
    principal: Principal = Depends(require_permission("academic.configure")),
    db: AsyncSession = Depends(get_db),
):
    if body.end_date <= body.start_date:
        unprocessable("INVALID_DATES", "end_date must be after start_date")
    overlap = (
        await db.execute(
            select(AcademicYear).where(
                AcademicYear.school_id == principal.school_id,
                AcademicYear.start_date <= body.end_date,
                AcademicYear.end_date >= body.start_date,
            )
        )
    ).scalar_one_or_none()
    if overlap:
        conflict("OVERLAPPING_ACADEMIC_YEAR", f"Dates overlap with academic year '{overlap.name}' (BR-ACA-001)")
    ay = AcademicYear(school_id=principal.school_id, name=body.name, start_date=body.start_date, end_date=body.end_date, status="OPEN")
    db.add(ay)
    await db.commit()
    return {"id": str(ay.id), "name": ay.name, "status": ay.status}


@router.get("/grade-levels")
async def list_grade_levels(
    principal: Principal = Depends(require_permission("academic.view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(select(GradeLevel).where(GradeLevel.school_id == principal.school_id).order_by(GradeLevel.sequence))).scalars().all()
    return [{"id": str(g.id), "code": g.code, "name_en": g.name_en, "name_km": g.name_km, "sequence": g.sequence, "stage": g.stage} for g in rows]


@router.get("/classes")
async def list_classes(
    academic_year_id: uuid.UUID | None = None,
    principal: Principal = Depends(require_permission("academic.view")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(SchoolClass).where(SchoolClass.school_id == principal.school_id)
    if academic_year_id:
        stmt = stmt.where(SchoolClass.academic_year_id == academic_year_id)
    scoped_c = await get_scoped_class_ids(db, principal)
    if scoped_c is not None:
        stmt = stmt.where(SchoolClass.id.in_(scoped_c or {uuid.uuid4()}))
    rows = (await db.execute(stmt.order_by(SchoolClass.name))).scalars().all()
    out = []
    for c in rows:
        cnt = (await db.execute(select(func.count()).where(Enrollment.class_id == c.id, Enrollment.status == "ACTIVE"))).scalar_one()
        out.append({
            "id": str(c.id),
            "name": c.name,
            "academic_year_id": str(c.academic_year_id),
            "grade_level_id": str(c.grade_level_id),
            "capacity": c.capacity,
            "active_students": cnt,
            "homeroom_staff_id": str(c.homeroom_staff_id) if c.homeroom_staff_id else None,
        })
    return out


@router.post("/classes", status_code=201)
async def create_class(
    body: ClassCreate,
    principal: Principal = Depends(require_permission("academic.configure")),
    db: AsyncSession = Depends(get_db),
):
    c = SchoolClass(
        school_id=principal.school_id,
        academic_year_id=body.academic_year_id,
        grade_level_id=body.grade_level_id,
        name=body.name.strip(),
        capacity=body.capacity,
        homeroom_staff_id=body.homeroom_staff_id,
    )
    db.add(c)
    await db.commit()
    return {"id": str(c.id), "name": c.name}


@router.get("/subjects")
async def list_subjects(
    principal: Principal = Depends(require_permission("academic.view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(select(Subject).where(Subject.school_id == principal.school_id).order_by(Subject.code))).scalars().all()
    return [{"id": str(s.id), "code": s.code, "name_en": s.name_en, "name_km": s.name_km, "subject_type": s.subject_type} for s in rows]


@router.post("/subjects", status_code=201)
async def create_subject(
    body: SubjectCreate,
    principal: Principal = Depends(require_permission("academic.configure")),
    db: AsyncSession = Depends(get_db),
):
    s = Subject(school_id=principal.school_id, code=body.code.upper(), name_en=body.name_en, name_km=body.name_km, subject_type=body.subject_type)
    db.add(s)
    await db.commit()
    return {"id": str(s.id), "code": s.code, "name_en": s.name_en}


@router.get("/class-subjects")
async def list_class_subjects(
    class_id: uuid.UUID | None = None,
    principal: Principal = Depends(require_permission("academic.view")),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(ClassSubject, SchoolClass, Subject)
        .join(SchoolClass, SchoolClass.id == ClassSubject.class_id)
        .join(Subject, Subject.id == ClassSubject.subject_id)
        .where(SchoolClass.school_id == principal.school_id)
    )
    if class_id:
        stmt = stmt.where(ClassSubject.class_id == class_id)
    rows = (await db.execute(stmt)).all()
    return [
        {
            "id": str(cs.id),
            "class_id": str(c.id),
            "class_name": c.name,
            "subject_id": str(s.id),
            "subject_code": s.code,
            "subject_name": s.name_en,
            "weekly_periods": cs.weekly_periods,
            "coefficient": float(cs.coefficient),
        }
        for cs, c, s in rows
    ]


@router.get("/staff")
async def list_staff(
    principal: Principal = Depends(require_permission("staff.view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(select(Staff).where(Staff.school_id == principal.school_id).order_by(Staff.staff_number))).scalars().all()
    return [
        {
            "id": str(s.id),
            "staff_number": s.staff_number,
            "first_name_en": s.first_name_en,
            "last_name_en": s.last_name_en,
            "first_name_km": s.first_name_km,
            "last_name_km": s.last_name_km,
            "position": s.position,
            "department": s.department,
            "phone": s.phone,
            "email": s.email,
            "is_teaching_eligible": s.is_teaching_eligible,
            "employment_status": s.employment_status,
        }
        for s in rows
    ]


@router.post("/staff", status_code=201)
async def create_staff(
    body: StaffCreate,
    principal: Principal = Depends(require_permission("staff.manage")),
    db: AsyncSession = Depends(get_db),
):
    s_no = await next_document_number(db, principal.school_id, "STAFF")
    st = Staff(
        school_id=principal.school_id,
        staff_number=s_no,
        first_name_en=body.first_name_en.strip(),
        last_name_en=body.last_name_en.strip(),
        first_name_km=body.first_name_km,
        last_name_km=body.last_name_km,
        gender=body.gender,
        phone=body.phone,
        email=body.email,
        position=body.position,
        department=body.department,
        is_teaching_eligible=body.is_teaching_eligible,
    )
    db.add(st)
    await db.commit()
    return {"id": str(st.id), "staff_number": st.staff_number}


@router.get("/leave-requests")
async def list_leave_requests(
    principal: Principal = Depends(require_permission("leave.request", "leave.approve")),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(select(LeaveRequest).where(LeaveRequest.school_id == principal.school_id).order_by(LeaveRequest.created_at.desc()))).scalars().all()
    return [
        {"id": str(l.id), "staff_id": str(l.staff_id), "leave_type": l.leave_type, "start_date": str(l.start_date), "end_date": str(l.end_date), "reason": l.reason, "status": l.status}
        for l in rows
    ]


@router.post("/leave-requests", status_code=201)
async def create_leave_request(
    body: LeaveRequestCreate,
    principal: Principal = Depends(require_permission("leave.request")),
    db: AsyncSession = Depends(get_db),
):
    if body.end_date < body.start_date:
        unprocessable("INVALID_DATES", "end_date must be on or after start_date")
    lr = LeaveRequest(
        school_id=principal.school_id,
        staff_id=body.staff_id,
        leave_type=body.leave_type,
        start_date=body.start_date,
        end_date=body.end_date,
        reason=body.reason,
        requested_by=principal.user.id,
    )
    db.add(lr)
    await db.commit()
    return {"id": str(lr.id), "status": lr.status}


@router.post("/leave-requests/{leave_id}/decision")
async def decide_leave_request(
    leave_id: uuid.UUID,
    body: LeaveDecision,
    principal: Principal = Depends(require_permission("leave.approve")),
    db: AsyncSession = Depends(get_db),
):
    lr = await db.get(LeaveRequest, leave_id)
    if not lr or lr.school_id != principal.school_id:
        not_found("LeaveRequest")
    enforce_segregation_of_duties(lr.requested_by, principal.user.id, "leave request")
    lr.status = body.decision
    lr.decided_by = principal.user.id
    lr.decided_at = datetime.now(timezone.utc)
    await db.commit()
    return {"id": str(lr.id), "status": lr.status}


@router.get("/timetables")
async def get_timetables(
    class_id: uuid.UUID | None = None,
    staff_id: uuid.UUID | None = None,
    principal: Principal = Depends(require_permission("timetable.view")),
    db: AsyncSession = Depends(get_db),
):
    versions = (
        await db.execute(select(TimetableVersion).where(TimetableVersion.school_id == principal.school_id).order_by(TimetableVersion.created_at.desc()))
    ).scalars().all()
    if not versions:
        return {"version": None, "entries": []}
    ver = versions[0]

    stmt = (
        select(TimetableEntry, SchoolClass, ClassSubject, Subject, Staff, Classroom, TimeSlot)
        .join(SchoolClass, SchoolClass.id == TimetableEntry.class_id)
        .join(ClassSubject, ClassSubject.id == TimetableEntry.class_subject_id)
        .join(Subject, Subject.id == ClassSubject.subject_id)
        .join(Staff, Staff.id == TimetableEntry.staff_id)
        .outerjoin(Classroom, Classroom.id == TimetableEntry.classroom_id)
        .join(TimeSlot, TimeSlot.id == TimetableEntry.time_slot_id)
        .where(TimetableEntry.timetable_version_id == ver.id)
    )
    if class_id:
        stmt = stmt.where(TimetableEntry.class_id == class_id)
    if staff_id:
        stmt = stmt.where(TimetableEntry.staff_id == staff_id)

    rows = (await db.execute(stmt.order_by(TimetableEntry.day_of_week, TimetableEntry.start_time))).all()
    return {
        "version": {"id": str(ver.id), "name": ver.name, "status": ver.status, "effective_from": str(ver.effective_from)},
        "entries": [
            {
                "id": str(e.id),
                "day_of_week": e.day_of_week,
                "slot_label": ts.label,
                "start_time": e.start_time.strftime("%H:%M"),
                "end_time": e.end_time.strftime("%H:%M"),
                "class_id": str(c.id),
                "class_name": c.name,
                "subject_name": subj.name_en,
                "teacher_name": f"{st.first_name_en} {st.last_name_en}",
                "classroom_name": rm.name if rm else "TBA",
            }
            for e, c, cs, subj, st, rm, ts in rows
        ],
    }


@router.post("/timetable-versions/{version_id}/entries", status_code=201)
async def add_timetable_entry(
    version_id: uuid.UUID,
    body: TimetableEntryCreate,
    principal: Principal = Depends(require_permission("timetable.manage")),
    db: AsyncSession = Depends(get_db),
):
    ver = await db.get(TimetableVersion, version_id)
    ts = await db.get(TimeSlot, body.time_slot_id)
    if not ver or not ts or ver.school_id != principal.school_id:
        not_found("TimetableVersion or TimeSlot")

    # BR-TTB-001 / TST-030: Conflict detection for teacher, classroom, and class
    existing = (
        await db.execute(
            select(TimetableEntry).where(
                TimetableEntry.timetable_version_id == ver.id,
                TimetableEntry.day_of_week == ts.day_of_week,
                TimetableEntry.start_time < ts.end_time,
                TimetableEntry.end_time > ts.start_time,
            )
        )
    ).scalars().all()

    for ex in existing:
        if ex.staff_id == body.staff_id:
            conflict("TIMETABLE_CONFLICT", "Teacher is already scheduled in an overlapping slot (BR-TTB-001)", details={"conflicting_entry_id": str(ex.id), "type": "TEACHER"})
        if body.classroom_id and ex.classroom_id == body.classroom_id:
            conflict("TIMETABLE_CONFLICT", "Classroom is already booked in an overlapping slot (BR-TTB-001)", details={"conflicting_entry_id": str(ex.id), "type": "CLASSROOM"})
        if ex.class_id == body.class_id:
            conflict("TIMETABLE_CONFLICT", "Class already has a lesson in an overlapping slot (BR-TTB-001)", details={"conflicting_entry_id": str(ex.id), "type": "CLASS"})

    entry = TimetableEntry(
        timetable_version_id=ver.id,
        class_id=body.class_id,
        class_subject_id=body.class_subject_id,
        staff_id=body.staff_id,
        classroom_id=body.classroom_id,
        time_slot_id=ts.id,
        day_of_week=ts.day_of_week,
        start_time=ts.start_time,
        end_time=ts.end_time,
        override_reason=body.override_reason,
    )
    db.add(entry)
    await db.commit()
    return {"id": str(entry.id), "day_of_week": entry.day_of_week, "start_time": entry.start_time.strftime("%H:%M")}


@router.get("/calendar-events")
async def list_calendar_events(
    principal: Principal = Depends(require_permission("academic.view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(select(CalendarEvent).where(CalendarEvent.school_id == principal.school_id).order_by(CalendarEvent.start_date))).scalars().all()
    return [
        {"id": str(e.id), "title_en": e.title_en, "title_km": e.title_km, "start_date": str(e.start_date), "end_date": str(e.end_date), "event_type": e.event_type, "affects_attendance": e.affects_attendance}
        for e in rows
    ]
