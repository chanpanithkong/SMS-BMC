from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_current_principal
from app.models.academic import Enrollment, SchoolClass, Staff
from app.models.attendance import AttendanceRecord, AttendanceSession, AttendanceStatus
from app.models.exam import ResultBatch, StudentSubjectResult
from app.models.finance import Invoice, Payment, PaymentReversal, Refund
from app.models.student import Admission, Student
from app.services.domain_service import calculate_attendance_rate, compute_invoice_financials

router = APIRouter(prefix="/dashboard", tags=["Executive Dashboard"])


def _period_start(period: str) -> date:
    today = date.today()
    p = period.upper()
    if p == "TODAY":
        return today
    if p == "7D":
        return today - timedelta(days=7)
    if p == "MTD":
        return today.replace(day=1)
    return today.replace(month=1, day=1)


@router.get("/summary")
async def get_dashboard_summary(
    period: str = Query("YTD", pattern="^(TODAY|7D|MTD|YTD)$"),
    principal: Principal = Depends(get_current_principal),
    db: AsyncSession = Depends(get_db),
):
    sid = principal.school_id
    start_d = _period_start(period)

    active_students = (
        await db.execute(select(func.count()).where(Student.school_id == sid, Student.status == "ENROLLED"))
    ).scalar_one()
    total_staff = (
        await db.execute(select(func.count()).where(Staff.school_id == sid, Staff.employment_status == "ACTIVE"))
    ).scalar_one()
    pending_admissions = (
        await db.execute(select(func.count()).where(Admission.school_id == sid, Admission.status.in_(["SUBMITTED", "UNDER_REVIEW"])))
    ).scalar_one()

    # Attendance rate
    att_rows = (
        await db.execute(
            select(AttendanceStatus.counts_as_eligible, AttendanceStatus.counts_as_attended)
            .join(AttendanceRecord, AttendanceRecord.status_id == AttendanceStatus.id)
            .join(AttendanceSession, AttendanceSession.id == AttendanceRecord.attendance_session_id)
            .where(AttendanceSession.school_id == sid, AttendanceSession.status != "CANCELLED")
        )
    ).all()
    att_calc = calculate_attendance_rate([(e, a) for e, a in att_rows])

    # Finance KPIs
    invs = (
        await db.execute(select(Invoice).where(Invoice.school_id == sid, Invoice.status != "VOID"))
    ).scalars().all()
    total_invoiced = Decimal("0.00")
    total_outstanding = Decimal("0.00")
    overdue_count = 0
    for inv in invs:
        fin = await compute_invoice_financials(db, inv)
        if inv.issue_date and inv.issue_date >= start_d:
            total_invoiced += fin["amount_due"]
        total_outstanding += fin["outstanding"]
        if inv.due_date < date.today() and fin["outstanding"] > 0:
            overdue_count += 1

    pays = (
        await db.execute(
            select(Payment).where(Payment.school_id == sid, Payment.status == "POSTED").order_by(Payment.payment_date.desc())
        )
    ).scalars().all()
    period_collected = sum((Decimal(str(p.amount)) for p in pays if p.payment_date >= start_d), Decimal("0.00"))

    # Payment method revenue mix (for Recharts Donut)
    mix_map: dict[str, float] = {}
    for p in pays:
        mix_map[p.method] = round(mix_map.get(p.method, 0.0) + float(p.amount), 2)
    revenue_mix = [{"name": k, "value": v} for k, v in mix_map.items()]

    # Monthly trend (Invoiced vs Collected for Recharts AreaChart)
    trend_map: dict[str, dict[str, float]] = {}
    for inv in invs:
        if inv.issue_date:
            lbl = inv.issue_date.strftime("%b %y")
            trend_map.setdefault(lbl, {"invoiced": 0.0, "collected": 0.0})
            trend_map[lbl]["invoiced"] = round(trend_map[lbl]["invoiced"] + float(inv.total_amount), 2)
    for p in pays:
        lbl = p.payment_date.strftime("%b %y")
        trend_map.setdefault(lbl, {"invoiced": 0.0, "collected": 0.0})
        trend_map[lbl]["collected"] = round(trend_map[lbl]["collected"] + float(p.amount), 2)

    trend = [{"label": k, "invoiced": v["invoiced"], "collected": v["collected"]} for k, v in list(trend_map.items())[-12:]]

    # Class capacity utilisation bars
    classes = (await db.execute(select(SchoolClass).where(SchoolClass.school_id == sid).order_by(SchoolClass.name))).scalars().all()
    class_bars = []
    for c in classes:
        cnt = (await db.execute(select(func.count()).where(Enrollment.class_id == c.id, Enrollment.status == "ACTIVE"))).scalar_one()
        cap = c.capacity or 40
        class_bars.append({"name": c.name, "enrolled": cnt, "capacity": cap, "pct": round(cnt / cap * 100, 1) if cap else 0})

    # Pending approvals
    pend_rev = (await db.execute(select(func.count()).where(PaymentReversal.school_id == sid, PaymentReversal.status == "REQUESTED"))).scalar_one()
    pend_rfd = (await db.execute(select(func.count()).where(Refund.school_id == sid, Refund.status == "REQUESTED"))).scalar_one()

    # Recent payments
    recent_pays = []
    for p in pays[:6]:
        stu = await db.get(Student, p.student_id)
        recent_pays.append({
            "id": str(p.id),
            "receipt_number": p.receipt_number,
            "student_name": f"{stu.first_name_en} {stu.last_name_en}" if stu else p.payer_name,
            "method": p.method,
            "amount": float(p.amount),
            "currency": p.currency,
            "payment_date": str(p.payment_date),
            "status": p.status,
        })

    # Term pass rate
    ssr_all = (
        await db.execute(
            select(StudentSubjectResult.is_pass)
            .join(ResultBatch, ResultBatch.id == StudentSubjectResult.result_batch_id)
            .where(ResultBatch.school_id == sid, StudentSubjectResult.is_current.is_(True))
        )
    ).scalars().all()
    pass_rate = round((sum(1 for x in ssr_all if x) / len(ssr_all) * 100), 1) if ssr_all else 100.0

    return {
        "period": period,
        "as_of": datetime.now(timezone.utc).isoformat(),
        "kpis": {
            "active_students": active_students,
            "total_staff": total_staff,
            "attendance_rate": att_calc["attendance_rate"],
            "term_pass_rate": pass_rate,
            "period_invoiced": float(total_invoiced),
            "period_collected": float(period_collected),
            "total_outstanding": float(total_outstanding),
            "overdue_invoices": overdue_count,
            "pending_admissions": pending_admissions,
            "pending_approvals": pend_rev + pend_rfd,
        },
        "trend": trend,
        "revenue_mix": revenue_mix,
        "class_utilisation": class_bars,
        "recent_payments": recent_pays,
    }
