from datetime import date
from decimal import Decimal
from io import BytesIO
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import Principal
from app.models.academic import Enrollment, GradeLevel, SchoolClass, Subject, ClassSubject
from app.models.attendance import AttendanceRecord, AttendanceSession, AttendanceStatus
from app.models.exam import ResultBatch, StudentSubjectResult
from app.models.finance import FinancialAdjustment, Invoice, Payment, PaymentAllocation, PaymentReversal, Refund
from app.models.iam import AuditLog, School
from app.models.student import Student
from app.services.domain_service import calculate_attendance_rate, compute_invoice_financials, write_audit_log
from app.services.pdf_service import build_table_report_pdf


REPORT_CATALOGUE = [
    {"code": "RPT-01", "name": "Student Enrolment Report", "domain": "Students", "permission": "report.enrolment", "formats": ["json", "pdf", "xlsx"], "description": "Active enrolment counts and movements by grade and class"},
    {"code": "RPT-02", "name": "Class List", "domain": "Students", "permission": "report.classlist", "formats": ["json", "pdf", "xlsx"], "description": "Roster of enrolled students per class"},
    {"code": "RPT-03", "name": "Student Profile Report", "domain": "Students", "permission": "report.studentprofile", "formats": ["json", "pdf"], "description": "Printable student profile and enrolment summary"},
    {"code": "RPT-04", "name": "Attendance Summary", "domain": "Academics", "permission": "report.attendance", "formats": ["json", "pdf", "xlsx"], "description": "Attendance rates by class and student using Section 14.3 rules"},
    {"code": "RPT-05", "name": "Student Attendance History", "domain": "Academics", "permission": "report.attendance", "formats": ["json", "pdf"], "description": "Detailed daily/session attendance log"},
    {"code": "RPT-06", "name": "Examination Results", "domain": "Academics", "permission": "report.results", "formats": ["json", "pdf", "xlsx"], "description": "Calculated subject results and grades"},
    {"code": "RPT-07", "name": "Class Performance Summary", "domain": "Academics", "permission": "report.performance", "formats": ["json", "pdf", "xlsx"], "description": "Mean, pass rate, and subject comparison"},
    {"code": "RPT-08", "name": "Student Report Card Summary", "domain": "Academics", "permission": "reportcard.generate", "formats": ["json", "pdf"], "description": "Published term report card summary"},
    {"code": "RPT-09", "name": "Fee Collection Summary", "domain": "Finance", "permission": "report.finance", "formats": ["json", "pdf", "xlsx"], "description": "Gross collected, reversals, refunds, and net cash by method"},
    {"code": "RPT-10", "name": "Outstanding Fee & Ageing Report", "domain": "Finance", "permission": "report.finance", "formats": ["json", "pdf", "xlsx"], "description": "Unpaid student invoices and overdue ageing buckets"},
    {"code": "RPT-11", "name": "Student Invoice Statement", "domain": "Finance", "permission": "invoice.view", "formats": ["json", "pdf", "xlsx"], "description": "Chronological student financial ledger"},
    {"code": "RPT-12", "name": "Payment Receipts Register", "domain": "Finance", "permission": "payment.view", "formats": ["json", "pdf"], "description": "Posted and reversed payment receipts"},
    {"code": "RPT-13", "name": "User Activity & Audit Report", "domain": "Governance", "permission": "audit.view", "formats": ["json", "pdf", "xlsx"], "description": "Security and operational audit log activity"},
]


def build_excel_bytes(title: str, columns: list[str], rows: list[list[Any]]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = title[:30]
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="1E293B")

    ws.append(columns)
    for cell in ws[1]:
        cell.font = header_font
        cell.fill = header_fill

    for row in rows:
        cleaned = []
        for v in row:
            if isinstance(v, Decimal):
                cleaned.append(float(v))
            else:
                cleaned.append(v)
        ws.append(cleaned)

    for col in ws.columns:
        max_len = max((len(str(c.value or "")) for c in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 42)

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


async def execute_report(
    db: AsyncSession,
    principal: Principal,
    code: str,
    filters: dict[str, Any],
    fmt: str = "json",
    locale: str = "en",
) -> dict[str, Any] | tuple[bytes, str, str]:
    school = await db.get(School, principal.school_id)
    school_name = school.name_en if school else "BMC International School"

    columns: list[str] = []
    rows: list[list[Any]] = []
    summary_lines: list[str] = []
    title = next((r["name"] for r in REPORT_CATALOGUE if r["code"] == code), code)

    if code == "RPT-01":
        columns = ["Grade", "Class", "Capacity", "Active", "Male", "Female", "Utilisation %"]
        classes = (await db.execute(select(SchoolClass).where(SchoolClass.school_id == principal.school_id))).scalars().all()
        grades = {g.id: g.name_en for g in (await db.execute(select(GradeLevel).where(GradeLevel.school_id == principal.school_id))).scalars().all()}
        total_active = 0
        for c in classes:
            enr_rows = (
                await db.execute(
                    select(Student.gender)
                    .join(Enrollment, Enrollment.student_id == Student.id)
                    .where(Enrollment.class_id == c.id, Enrollment.status == "ACTIVE")
                )
            ).scalars().all()
            act = len(enr_rows)
            male = sum(1 for g in enr_rows if (g or "").upper() == "MALE")
            female = act - male
            cap = c.capacity or 0
            util = round((act / cap * 100), 1) if cap > 0 else 0.0
            total_active += act
            rows.append([grades.get(c.grade_level_id, "-"), c.name, cap, act, male, female, util])
        summary_lines.append(f"Total Active Students: {total_active}")

    elif code in ("RPT-02", "RPT-03"):
        columns = ["Student ID", "Name (EN)", "Name (KM)", "Gender", "DOB", "Status"]
        students = (await db.execute(select(Student).where(Student.school_id == principal.school_id).order_by(Student.last_name_en))).scalars().all()
        for s in students:
            rows.append([s.student_number, f"{s.first_name_en} {s.last_name_en}", f"{s.first_name_km or ''} {s.last_name_km or ''}".strip(), s.gender, str(s.date_of_birth), s.status])
        summary_lines.append(f"Total Students Listed: {len(rows)}")

    elif code in ("RPT-04", "RPT-05"):
        columns = ["Student ID", "Student Name", "Eligible", "Attended", "Attendance Rate %"]
        statuses = {st.id: st for st in (await db.execute(select(AttendanceStatus).where(AttendanceStatus.school_id == principal.school_id))).scalars().all()}
        students = (await db.execute(select(Student).where(Student.school_id == principal.school_id).order_by(Student.student_number))).scalars().all()
        for s in students:
            recs = (
                await db.execute(
                    select(AttendanceRecord.status_id)
                    .join(AttendanceSession, AttendanceSession.id == AttendanceRecord.attendance_session_id)
                    .where(AttendanceRecord.student_id == s.id, AttendanceSession.status != "CANCELLED")
                )
            ).scalars().all()
            pairs = [(statuses[sid].counts_as_eligible, statuses[sid].counts_as_attended) for sid in recs if sid in statuses]
            calc = calculate_attendance_rate(pairs)
            rows.append([s.student_number, f"{s.first_name_en} {s.last_name_en}", calc["eligible_sessions"], calc["attended_sessions"], calc["attendance_rate"]])
        summary_lines.append(f"Students Evaluated: {len(rows)}")

    elif code in ("RPT-06", "RPT-07", "RPT-08"):
        columns = ["Student ID", "Student Name", "Subject", "Final %", "Grade", "Pass"]
        ssr_rows = (
            await db.execute(
                select(StudentSubjectResult, Student, ResultBatch, ClassSubject, Subject)
                .join(Student, Student.id == StudentSubjectResult.student_id)
                .join(ResultBatch, ResultBatch.id == StudentSubjectResult.result_batch_id)
                .join(ClassSubject, ClassSubject.id == ResultBatch.class_subject_id)
                .join(Subject, Subject.id == ClassSubject.subject_id)
                .where(ResultBatch.school_id == principal.school_id, StudentSubjectResult.is_current.is_(True))
                .limit(200)
            )
        ).all()
        passed = 0
        for ssr, stu, _rb, _cs, subj in ssr_rows:
            if ssr.is_pass:
                passed += 1
            rows.append([stu.student_number, f"{stu.first_name_en} {stu.last_name_en}", subj.name_en, float(ssr.final_percent), ssr.grade_label_en, "PASS" if ssr.is_pass else "FAIL"])
        rate = round((passed / len(rows) * 100), 2) if rows else 0.0
        summary_lines.append(f"Results Count: {len(rows)} | Pass Rate: {rate}%")

    elif code == "RPT-09":
        columns = ["Receipt No", "Date", "Payer", "Method", "Currency", "Amount", "Status"]
        pays = (await db.execute(select(Payment).where(Payment.school_id == principal.school_id).order_by(Payment.payment_date.desc()))).scalars().all()
        gross = Decimal("0.00")
        rev = Decimal("0.00")
        for p in pays:
            amt = Decimal(str(p.amount))
            gross += amt
            if p.status == "REVERSED":
                rev += amt
            rows.append([p.receipt_number, str(p.payment_date), p.payer_name, p.method, p.currency, float(amt), p.status])
        net = gross - rev
        summary_lines.append(f"Gross Collected: USD {gross:.2f} | Reversed: USD {rev:.2f} | Net Collected: USD {net:.2f}")

    elif code in ("RPT-10", "RPT-11"):
        columns = ["Invoice No", "Student", "Due Date", "Amount Due", "Paid", "Outstanding", "Status", "Ageing"]
        invs = (
            await db.execute(
                select(Invoice, Student)
                .join(Student, Student.id == Invoice.student_id)
                .where(Invoice.school_id == principal.school_id, Invoice.status != "VOID")
                .order_by(Invoice.due_date.asc())
            )
        ).all()
        today = date.today()
        total_out = Decimal("0.00")
        for inv, stu in invs:
            fin = await compute_invoice_financials(db, inv)
            out = fin["outstanding"]
            total_out += out
            days_over = max(0, (today - inv.due_date).days) if out > 0 else 0
            bucket = "Current" if days_over == 0 else ("1-30d" if days_over <= 30 else ("31-60d" if days_over <= 60 else "60+d"))
            rows.append([inv.invoice_number or "DRAFT", f"{stu.first_name_en} {stu.last_name_en}", str(inv.due_date), float(fin["amount_due"]), float(fin["amount_paid"]), float(out), inv.status, bucket])
        summary_lines.append(f"Total Outstanding: USD {total_out:.2f}")

    elif code == "RPT-12":
        columns = ["Receipt No", "Date", "Payer", "Method", "Amount", "Status"]
        pays = (await db.execute(select(Payment).where(Payment.school_id == principal.school_id).order_by(Payment.payment_date.desc()))).scalars().all()
        for p in pays:
            rows.append([p.receipt_number, str(p.payment_date), p.payer_name, p.method, float(p.amount), p.status])
        summary_lines.append(f"Total Receipts: {len(rows)}")

    elif code == "RPT-13":
        columns = ["Timestamp", "Actor", "Action", "Entity", "Outcome", "IP"]
        logs = (await db.execute(select(AuditLog).where(AuditLog.school_id == principal.school_id).order_by(AuditLog.occurred_at.desc()).limit(250))).scalars().all()
        for l in logs:
            rows.append([l.occurred_at.strftime("%Y-%m-%d %H:%M"), l.actor_name, l.action, l.entity_type, l.outcome, l.ip_address or "-"])
        summary_lines.append(f"Audit Entries: {len(rows)}")

    if fmt in ("pdf", "xlsx"):
        await write_audit_log(
            db,
            school_id=principal.school_id,
            actor_user_id=principal.user.id,
            actor_name=principal.user.display_name,
            actor_roles=principal.roles,
            action=f"report.export.{fmt}",
            entity_type="report",
            changes={"code": code, "filters": filters, "row_count": len(rows)},
        )
        await db.commit()

    if fmt == "pdf":
        data = build_table_report_pdf(
            title=f"{code} — {title}",
            school_name=school_name,
            columns=columns,
            rows=rows,
            filters_summary=str(filters),
            actor_name=principal.user.display_name,
            locale=locale,
            summary_lines=summary_lines,
        )
        return data, "application/pdf", f"{code}.pdf"

    if fmt == "xlsx":
        data = build_excel_bytes(code, columns, rows)
        return (
            data,
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            f"{code}.xlsx",
        )

    return {
        "code": code,
        "title": title,
        "columns": columns,
        "rows": rows,
        "row_count": len(rows),
        "summary": summary_lines,
    }
