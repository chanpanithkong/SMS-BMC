import uuid
from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_scoped_class_ids, get_scoped_student_ids, require_permission
from app.core.exceptions import conflict, not_found, unprocessable
from app.models.academic import CalendarEvent, Enrollment, SchoolClass
from app.models.attendance import AttendanceCorrection, AttendanceRecord, AttendanceSession, AttendanceStatus
from app.models.student import Student
from app.services.domain_service import calculate_attendance_rate, enforce_segregation_of_duties, write_audit_log

router = APIRouter(tags=["Attendance"])


class AttendanceRecordIn(BaseModel):
    student_id: uuid.UUID
    status_code: str
    remark: str | None = None
    minutes_late: int | None = None


class AttendanceSessionUpsert(BaseModel):
    class_id: uuid.UUID
    session_date: date
    session_type: str = "DAILY"
    records: list[AttendanceRecordIn]
    submit: bool = True
    row_version: int | None = None


class CorrectionRequestIn(BaseModel):
    new_status_code: str
    reason: str


class CorrectionDecisionIn(BaseModel):
    decision: str  # APPROVED, REJECTED
    note: str | None = None


@router.get("/attendance/statuses")
async def list_attendance_statuses(
    principal: Principal = Depends(require_permission("attendance.view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(select(AttendanceStatus).where(AttendanceStatus.school_id == principal.school_id, AttendanceStatus.is_active.is_(True)))).scalars().all()
    return [
        {
            "id": str(s.id),
            "code": s.code,
            "label_en": s.label_en,
            "label_km": s.label_km,
            "counts_as_attended": s.counts_as_attended,
            "counts_as_eligible": s.counts_as_eligible,
            "requires_reason": s.requires_reason,
            "colour": s.colour,
        }
        for s in rows
    ]


@router.get("/attendance/sessions")
async def list_attendance_sessions(
    class_id: uuid.UUID | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    principal: Principal = Depends(require_permission("attendance.view")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(AttendanceSession, SchoolClass).join(SchoolClass, SchoolClass.id == AttendanceSession.class_id).where(AttendanceSession.school_id == principal.school_id)
    scoped_c = await get_scoped_class_ids(db, principal)
    if scoped_c is not None:
        stmt = stmt.where(AttendanceSession.class_id.in_(scoped_c or {uuid.uuid4()}))
    if class_id:
        stmt = stmt.where(AttendanceSession.class_id == class_id)
    if date_from:
        stmt = stmt.where(AttendanceSession.session_date >= date_from)
    if date_to:
        stmt = stmt.where(AttendanceSession.session_date <= date_to)

    rows = (await db.execute(stmt.order_by(AttendanceSession.session_date.desc()).limit(100))).all()
    out = []
    for sess, cls in rows:
        recs = (
            await db.execute(
                select(AttendanceRecord, Student, AttendanceStatus)
                .join(Student, Student.id == AttendanceRecord.student_id)
                .join(AttendanceStatus, AttendanceStatus.id == AttendanceRecord.status_id)
                .where(AttendanceRecord.attendance_session_id == sess.id)
            )
        ).all()
        out.append({
            "id": str(sess.id),
            "class_id": str(cls.id),
            "class_name": cls.name,
            "session_date": str(sess.session_date),
            "session_type": sess.session_type,
            "status": sess.status,
            "row_version": sess.row_version,
            "records": [
                {
                    "id": str(r.id),
                    "student_id": str(stu.id),
                    "student_number": stu.student_number,
                    "student_name": f"{stu.first_name_en} {stu.last_name_en}",
                    "status_code": st.code,
                    "status_label": st.label_en,
                    "remark": r.remark,
                    "minutes_late": r.minutes_late,
                }
                for r, stu, st in recs
            ],
        })
    return out


@router.put("/attendance/sessions")
async def upsert_attendance_session(
    body: AttendanceSessionUpsert,
    principal: Principal = Depends(require_permission("attendance.record")),
    db: AsyncSession = Depends(get_db),
):
    # BR-ATT-005: Check non-school day / holiday
    holiday = (
        await db.execute(
            select(CalendarEvent).where(
                CalendarEvent.school_id == principal.school_id,
                CalendarEvent.affects_attendance.is_(True),
                CalendarEvent.start_date <= body.session_date,
                CalendarEvent.end_date >= body.session_date,
            )
        )
    ).scalar_one_or_none()
    if holiday:
        unprocessable("NON_SCHOOL_DAY", f"Cannot record attendance on holiday/non-school day: {holiday.title_en}")

    # BR-ATT-004 / TST-042: Edit window lock (default 2 days)
    if (date.today() - body.session_date).days > 2 and "ACADADMIN" not in principal.roles:
        unprocessable("ATTENDANCE_LOCKED", "Attendance edit window has elapsed; submit an attendance correction request (BR-ATT-004)")

    # Upsert session (BR-ATT-002 / TST-044: no duplicate session)
    sess = (
        await db.execute(
            select(AttendanceSession).where(
                AttendanceSession.class_id == body.class_id,
                AttendanceSession.session_date == body.session_date,
                AttendanceSession.session_type == body.session_type,
            )
        )
    ).scalar_one_or_none()

    if sess:
        if sess.status == "LOCKED":
            unprocessable("ATTENDANCE_LOCKED", "Attendance session is locked; use correction workflow")
        if body.row_version is not None and body.row_version != sess.row_version:
            conflict("STALE_VERSION", "Attendance session was modified concurrently")
        sess.row_version += 1
    else:
        sess = AttendanceSession(
            school_id=principal.school_id,
            class_id=body.class_id,
            session_date=body.session_date,
            session_type=body.session_type,
            status="OPEN",
            recorded_by=principal.user.id,
        )
        db.add(sess)
        await db.flush()

    statuses = {
        s.code: s
        for s in (await db.execute(select(AttendanceStatus).where(AttendanceStatus.school_id == principal.school_id))).scalars().all()
    }

    for rec_in in body.records:
        if rec_in.status_code not in statuses:
            unprocessable("INVALID_STATUS", f"Unknown attendance status '{rec_in.status_code}'")

        # BR-ATT-005 / TST-041: Student must be actively enrolled on session_date
        enr = (
            await db.execute(
                select(Enrollment).where(
                    Enrollment.student_id == rec_in.student_id,
                    Enrollment.class_id == body.class_id,
                    Enrollment.start_date <= body.session_date,
                )
            )
        ).scalar_one_or_none()
        if not enr or (enr.end_date is not None and enr.end_date < body.session_date):
            unprocessable("STUDENT_NOT_ENROLLED", f"Student {rec_in.student_id} is not enrolled in this class on {body.session_date} (BR-ATT-005)")

        existing_rec = (
            await db.execute(
                select(AttendanceRecord).where(
                    AttendanceRecord.attendance_session_id == sess.id,
                    AttendanceRecord.student_id == rec_in.student_id,
                )
            )
        ).scalar_one_or_none()
        if existing_rec:
            existing_rec.status_id = statuses[rec_in.status_code].id
            existing_rec.remark = rec_in.remark
            existing_rec.minutes_late = rec_in.minutes_late
        else:
            db.add(
                AttendanceRecord(
                    attendance_session_id=sess.id,
                    student_id=rec_in.student_id,
                    enrollment_id=enr.id,
                    status_id=statuses[rec_in.status_code].id,
                    remark=rec_in.remark,
                    minutes_late=rec_in.minutes_late,
                )
            )

    if body.submit:
        sess.status = "SUBMITTED"
        sess.submitted_at = datetime.now(timezone.utc)

    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="attendance.session.upsert",
        entity_type="attendance_session",
        entity_id=sess.id,
        changes={"class_id": str(body.class_id), "date": str(body.session_date), "count": len(body.records)},
    )
    await db.commit()
    return {"id": str(sess.id), "status": sess.status, "row_version": sess.row_version}


@router.post("/attendance/records/{record_id}/corrections", status_code=201)
async def request_attendance_correction(
    record_id: uuid.UUID,
    body: CorrectionRequestIn,
    principal: Principal = Depends(require_permission("attendance.correct.request")),
    db: AsyncSession = Depends(get_db),
):
    rec = await db.get(AttendanceRecord, record_id)
    if not rec:
        not_found("AttendanceRecord")
    new_st = (
        await db.execute(
            select(AttendanceStatus).where(AttendanceStatus.school_id == principal.school_id, AttendanceStatus.code == body.new_status_code)
        )
    ).scalar_one_or_none()
    if not new_st:
        unprocessable("INVALID_STATUS", f"Unknown attendance status '{body.new_status_code}'")

    corr = AttendanceCorrection(
        school_id=principal.school_id,
        attendance_record_id=rec.id,
        old_status_id=rec.status_id,
        new_status_id=new_st.id,
        reason=body.reason,
        requested_by=principal.user.id,
        status="REQUESTED",
    )
    db.add(corr)
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="attendance.correction.request",
        entity_type="attendance_correction",
        entity_id=corr.id,
        reason=body.reason,
    )
    await db.commit()
    return {"id": str(corr.id), "status": corr.status}


@router.post("/attendance/corrections/{correction_id}/decision")
async def decide_attendance_correction(
    correction_id: uuid.UUID,
    body: CorrectionDecisionIn,
    principal: Principal = Depends(require_permission("attendance.correct.approve")),
    db: AsyncSession = Depends(get_db),
):
    corr = await db.get(AttendanceCorrection, correction_id)
    if not corr or corr.school_id != principal.school_id:
        not_found("AttendanceCorrection")
    enforce_segregation_of_duties(corr.requested_by, principal.user.id, "attendance correction")

    corr.status = body.decision
    corr.decided_by = principal.user.id
    corr.decided_at = datetime.now(timezone.utc)
    corr.decision_note = body.note

    if body.decision == "APPROVED":
        rec = await db.get(AttendanceRecord, corr.attendance_record_id)
        if rec:
            rec.status_id = corr.new_status_id

    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="attendance.correction.decision",
        entity_type="attendance_correction",
        entity_id=corr.id,
        changes={"decision": body.decision},
        reason=body.note,
    )
    await db.commit()
    return {"id": str(corr.id), "status": corr.status}


@router.get("/students/{student_id}/attendance")
async def get_student_attendance(
    student_id: uuid.UUID,
    principal: Principal = Depends(require_permission("attendance.view")),
    db: AsyncSession = Depends(get_db),
):
    scoped_ids = await get_scoped_student_ids(db, principal)
    if scoped_ids is not None and student_id not in scoped_ids:
        not_found("Student")

    rows = (
        await db.execute(
            select(AttendanceRecord, AttendanceSession, AttendanceStatus)
            .join(AttendanceSession, AttendanceSession.id == AttendanceRecord.attendance_session_id)
            .join(AttendanceStatus, AttendanceStatus.id == AttendanceRecord.status_id)
            .where(AttendanceRecord.student_id == student_id, AttendanceSession.status != "CANCELLED")
            .order_by(AttendanceSession.session_date.desc())
        )
    ).all()

    pairs = [(st.counts_as_eligible, st.counts_as_attended) for _r, _s, st in rows]
    summary = calculate_attendance_rate(pairs)
    return {
        "student_id": str(student_id),
        "summary": summary,
        "records": [
            {
                "id": str(r.id),
                "date": str(s.session_date),
                "status_code": st.code,
                "status_label": st.label_en,
                "colour": st.colour,
                "remark": r.remark,
            }
            for r, s, st in rows
        ],
    }
