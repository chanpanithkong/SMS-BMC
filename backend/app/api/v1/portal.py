import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_scoped_student_ids, require_permission
from app.core.exceptions import not_found
from app.models.academic import ClassSubject, Enrollment, SchoolClass, Subject, Term
from app.models.attendance import AttendanceRecord, AttendanceSession, AttendanceStatus
from app.models.comms import Announcement, IssuedDocument
from app.models.exam import ResultBatch, StudentSubjectResult
from app.models.finance import Invoice, Payment
from app.models.student import Student
from app.services.domain_service import calculate_attendance_rate, compute_invoice_financials

router = APIRouter(prefix="/portal", tags=["Parent & Student Portal"])


@router.get("/children")
async def list_portal_children(
    principal: Principal = Depends(require_permission("portal.view")),
    db: AsyncSession = Depends(get_db),
):
    scoped_ids = await get_scoped_student_ids(db, principal)
    if not scoped_ids:
        return []
    students = (await db.execute(select(Student).where(Student.id.in_(scoped_ids)))).scalars().all()
    out = []
    for stu in students:
        enr = (
            await db.execute(
                select(Enrollment, SchoolClass)
                .join(SchoolClass, SchoolClass.id == Enrollment.class_id)
                .where(Enrollment.student_id == stu.id, Enrollment.status == "ACTIVE")
            )
        ).first()
        att_rows = (
            await db.execute(
                select(AttendanceStatus.counts_as_eligible, AttendanceStatus.counts_as_attended)
                .join(AttendanceRecord, AttendanceRecord.status_id == AttendanceStatus.id)
                .where(AttendanceRecord.student_id == stu.id)
            )
        ).all()
        att = calculate_attendance_rate([(e, a) for e, a in att_rows])

        invs = (
            await db.execute(select(Invoice).where(Invoice.student_id == stu.id, Invoice.status != "VOID"))
        ).scalars().all()
        outstanding = 0.0
        for inv in invs:
            fin = await compute_invoice_financials(db, inv)
            outstanding += float(fin["outstanding"])

        out.append({
            "id": str(stu.id),
            "student_number": stu.student_number,
            "first_name_en": stu.first_name_en,
            "last_name_en": stu.last_name_en,
            "first_name_km": stu.first_name_km,
            "last_name_km": stu.last_name_km,
            "status": stu.status,
            "class_name": enr[1].name if enr else "Unassigned",
            "class_id": str(enr[1].id) if enr else None,
            "attendance_rate": att["attendance_rate"],
            "outstanding_balance": round(outstanding, 2),
        })
    return out


@router.get("/students/{student_id}/overview")
async def get_portal_student_overview(
    student_id: uuid.UUID,
    principal: Principal = Depends(require_permission("portal.view")),
    db: AsyncSession = Depends(get_db),
):
    scoped_ids = await get_scoped_student_ids(db, principal)
    if scoped_ids is not None and student_id not in scoped_ids:
        not_found("Student")

    stu = await db.get(Student, student_id)
    if not stu:
        not_found("Student")

    # Attendance
    att_rows = (
        await db.execute(
            select(AttendanceRecord, AttendanceSession, AttendanceStatus)
            .join(AttendanceSession, AttendanceSession.id == AttendanceRecord.attendance_session_id)
            .join(AttendanceStatus, AttendanceStatus.id == AttendanceRecord.status_id)
            .where(AttendanceRecord.student_id == stu.id, AttendanceSession.status != "CANCELLED")
            .order_by(AttendanceSession.session_date.desc())
            .limit(20)
        )
    ).all()
    att_summary = calculate_attendance_rate([(st.counts_as_eligible, st.counts_as_attended) for _r, _s, st in att_rows])

    # Published Results only (TST-053)
    res_rows = (
        await db.execute(
            select(StudentSubjectResult, ResultBatch, ClassSubject, Subject, Term)
            .join(ResultBatch, ResultBatch.id == StudentSubjectResult.result_batch_id)
            .join(ClassSubject, ClassSubject.id == ResultBatch.class_subject_id)
            .join(Subject, Subject.id == ClassSubject.subject_id)
            .join(Term, Term.id == ResultBatch.term_id)
            .where(
                StudentSubjectResult.student_id == stu.id,
                StudentSubjectResult.is_current.is_(True),
                ResultBatch.status == "PUBLISHED",
            )
        )
    ).all()

    # Invoices & Payments
    invs = (await db.execute(select(Invoice).where(Invoice.student_id == stu.id, Invoice.status != "VOID").order_by(Invoice.due_date.desc()))).scalars().all()
    inv_list = []
    for inv in invs:
        fin = await compute_invoice_financials(db, inv)
        inv_list.append({
            "id": str(inv.id),
            "invoice_number": inv.invoice_number,
            "due_date": str(inv.due_date),
            "amount_due": float(fin["amount_due"]),
            "amount_paid": float(fin["amount_paid"]),
            "outstanding": float(fin["outstanding"]),
            "status": inv.status,
            "currency": inv.currency,
        })

    pays = (await db.execute(select(Payment).where(Payment.student_id == stu.id).order_by(Payment.payment_date.desc()).limit(10))).scalars().all()
    docs = (await db.execute(select(IssuedDocument).where(IssuedDocument.student_id == stu.id, IssuedDocument.status == "VALID"))).scalars().all()
    anns = (await db.execute(select(Announcement).where(Announcement.school_id == stu.school_id, Announcement.status == "PUBLISHED").order_by(Announcement.publish_at.desc()).limit(5))).scalars().all()

    return {
        "student": {
            "id": str(stu.id),
            "student_number": stu.student_number,
            "first_name_en": stu.first_name_en,
            "last_name_en": stu.last_name_en,
            "first_name_km": stu.first_name_km,
            "last_name_km": stu.last_name_km,
            "status": stu.status,
        },
        "attendance": {
            "summary": att_summary,
            "recent": [{"date": str(s.session_date), "code": st.code, "label": st.label_en, "colour": st.colour} for _r, s, st in att_rows[:10]],
        },
        "results": [
            {"subject": subj.name_en, "term": t.name_en, "final_percent": float(ssr.final_percent), "grade": ssr.grade_label_en, "is_pass": ssr.is_pass}
            for ssr, _rb, _cs, subj, t in res_rows
        ],
        "invoices": inv_list,
        "payments": [{"id": str(p.id), "receipt_number": p.receipt_number, "payment_date": str(p.payment_date), "amount": float(p.amount), "currency": p.currency, "method": p.method, "status": p.status} for p in pays],
        "documents": [{"id": str(d.id), "serial_number": d.serial_number, "document_type": d.document_type, "verification_code": d.verification_code, "issued_at": d.issued_at.strftime("%Y-%m-%d")} for d in docs],
        "announcements": [{"id": str(a.id), "title_en": a.title_en, "title_km": a.title_km, "body_en": a.body_en, "priority": a.priority} for a in anns],
    }
