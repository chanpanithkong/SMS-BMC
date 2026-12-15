import uuid
from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import forbidden, unprocessable
from app.models.finance import (
    FinancialAdjustment,
    Invoice,
    JournalEntry,
    JournalLine,
    Payment,
    PaymentAllocation,
    Refund,
)
from app.models.iam import AuditLog, NumberingSequence


DEFAULT_PATTERNS: dict[str, str] = {
    "STUDENT": "STU-{YYYY}-{SEQ:05d}",
    "ADMISSION": "ADM-{YYYY}-{SEQ:05d}",
    "STAFF": "STF-{YYYY}-{SEQ:04d}",
    "INVOICE": "INV-{YYYY}-{SEQ:06d}",
    "RECEIPT": "RCT-{YYYY}-{SEQ:06d}",
    "REFUND": "RFD-{YYYY}-{SEQ:05d}",
    "JOURNAL": "JRN-{YYYY}-{SEQ:06d}",
    "CERTIFICATE": "DOC-{YYYY}-{SEQ:05d}",
}


async def next_document_number(
    db: AsyncSession,
    school_id: uuid.UUID,
    sequence_key: str,
    period_key: str | None = None,
) -> str:
    """Concurrency-safe sequential document numbering using SELECT ... FOR UPDATE."""
    period = period_key or str(date.today().year)
    stmt = (
        select(NumberingSequence)
        .where(
            NumberingSequence.school_id == school_id,
            NumberingSequence.sequence_key == sequence_key,
            NumberingSequence.period_key == period,
        )
        .with_for_update()
    )
    seq = (await db.execute(stmt)).scalar_one_or_none()
    if not seq:
        pattern = DEFAULT_PATTERNS.get(sequence_key, f"{sequence_key[:3]}-{{YYYY}}-{{SEQ:05d}}")
        seq = NumberingSequence(
            school_id=school_id,
            sequence_key=sequence_key,
            period_key=period,
            next_value=1,
            pattern=pattern,
        )
        db.add(seq)
        await db.flush()

    val = seq.next_value
    seq.next_value = val + 1
    await db.flush()

    return seq.pattern.format(YYYY=period, SEQ=val)


async def write_audit_log(
    db: AsyncSession,
    *,
    school_id: uuid.UUID,
    actor_user_id: uuid.UUID | None,
    actor_name: str,
    actor_roles: list[str],
    action: str,
    entity_type: str,
    entity_id: uuid.UUID | None = None,
    changes: dict[str, Any] | None = None,
    reason: str | None = None,
    request_id: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
    outcome: str = "SUCCESS",
) -> AuditLog:
    entry = AuditLog(
        school_id=school_id,
        actor_user_id=actor_user_id,
        actor_name=actor_name,
        actor_roles=actor_roles,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        changes=changes,
        reason=reason,
        request_id=request_id,
        ip_address=ip_address,
        user_agent=user_agent,
        outcome=outcome,
    )
    db.add(entry)
    await db.flush()
    return entry


def enforce_segregation_of_duties(
    requester_id: uuid.UUID | None,
    approver_id: uuid.UUID,
    context: str = "request",
) -> None:
    """Enforces BR-FIN-009, BR-GRD-006, and attendance correction SoD."""
    if requester_id is not None and requester_id == approver_id:
        forbidden(
            f"Segregation of duties: you cannot approve your own {context}",
            code="SELF_APPROVAL_NOT_ALLOWED",
        )


def calculate_attendance_rate(
    records: list[tuple[bool, bool]],
) -> dict[str, Any]:
    """
    SRS Section 14.3 Attendance Rate Definition.
    Each tuple is (counts_as_eligible, counts_as_attended).
    Attendance Rate (%) = eligible_attended / eligible_total * 100 (rounded to 2 decimals).
    """
    eligible = 0
    attended = 0
    for is_eligible, is_attended in records:
        if is_eligible:
            eligible += 1
            if is_attended:
                attended += 1
    if eligible == 0:
        rate = Decimal("100.00")
    else:
        rate = (Decimal(attended) * Decimal("100") / Decimal(eligible)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
    return {
        "eligible_sessions": eligible,
        "attended_sessions": attended,
        "attendance_rate": float(rate),
    }


def calculate_weighted_result(
    components: list[dict[str, Any]],
    boundaries: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    Deterministic SRS Section 6.7 / NFR-INT-008 grade calculation engine.
    components: [{
        "component_id": str,
        "name": str,
        "weight_percent": Decimal,
        "calculation_method": "AVERAGE_OF_PERCENT" | "SUM_OF_MARKS",
        "scores": [{"score": Decimal | None, "max_score": Decimal, "special_code": str | None}]
    }]
    Rules:
    - Weights must sum to 100.00 (BR-GRD-001)
    - EXC (Exempt) excluded from component denominator (TST-057)
    - ABS (Absent) treated as 0
    - INC (Incomplete) excluded unless all scores in component are INC
    """
    total_weight = sum((Decimal(str(c["weight_percent"])) for c in components), Decimal("0"))
    if total_weight != Decimal("100") and total_weight != Decimal("100.00"):
        unprocessable(
            "WEIGHTS_INVALID",
            f"Assessment component weights must total 100%, got {total_weight}%",
        )

    breakdown: list[dict[str, Any]] = []
    weighted_sum = Decimal("0")
    effective_weight_sum = Decimal("0")

    for comp in components:
        weight = Decimal(str(comp["weight_percent"]))
        method = comp.get("calculation_method", "AVERAGE_OF_PERCENT")
        valid_scores: list[tuple[Decimal, Decimal]] = []

        for s in comp.get("scores", []):
            special = s.get("special_code")
            max_sc = Decimal(str(s["max_score"]))
            if special == "EXC":
                continue
            if special == "ABS":
                valid_scores.append((Decimal("0"), max_sc))
            elif special == "INC":
                continue
            elif s.get("score") is not None:
                valid_scores.append((Decimal(str(s["score"])), max_sc))

        if not valid_scores:
            comp_pct = Decimal("0.00")
            contribution = Decimal("0.00")
        else:
            if method == "SUM_OF_MARKS":
                num = sum((sc for sc, _ in valid_scores), Decimal("0"))
                den = sum((mx for _, mx in valid_scores), Decimal("0"))
                comp_pct = (num * Decimal("100") / den) if den > 0 else Decimal("0")
            else:
                pcts = [(sc * Decimal("100") / mx) for sc, mx in valid_scores if mx > 0]
                comp_pct = (sum(pcts, Decimal("0")) / Decimal(len(pcts))) if pcts else Decimal("0")

            comp_pct = comp_pct.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            contribution = (comp_pct * weight / Decimal("100")).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            weighted_sum += comp_pct * weight / Decimal("100")
            effective_weight_sum += weight

        breakdown.append(
            {
                "component_id": str(comp.get("component_id", "")),
                "name": comp.get("name", ""),
                "weight_percent": float(weight),
                "component_percent": float(comp_pct),
                "contribution": float(contribution),
            }
        )

    if effective_weight_sum > 0 and effective_weight_sum < Decimal("100"):
        final_pct = (weighted_sum * Decimal("100") / effective_weight_sum).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
    else:
        final_pct = weighted_sum.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    matched = None
    sorted_b = sorted(boundaries, key=lambda b: Decimal(str(b["min_percent"])), reverse=True)
    for b in sorted_b:
        lo = Decimal(str(b["min_percent"]))
        hi = Decimal(str(b["max_percent"]))
        if lo <= final_pct <= hi:
            matched = b
            break
    if not matched and sorted_b:
        matched = sorted_b[-1]

    return {
        "component_breakdown": breakdown,
        "final_percent": final_pct,
        "grade_label_en": matched["grade_label_en"] if matched else ("Pass" if final_pct >= Decimal("50") else "Fail"),
        "grade_label_km": matched.get("grade_label_km") if matched else None,
        "grade_point": Decimal(str(matched["grade_point"])) if matched and matched.get("grade_point") is not None else None,
        "is_pass": bool(matched["is_pass"]) if matched else (final_pct >= Decimal("50")),
    }


async def compute_invoice_financials(db: AsyncSession, invoice: Invoice) -> dict[str, Decimal]:
    """Derives invoice amount_due, paid, and outstanding from transactions (BR-FIN-011)."""
    adj_rows = (
        await db.execute(
            select(FinancialAdjustment.adjustment_type, FinancialAdjustment.amount).where(
                FinancialAdjustment.invoice_id == invoice.id,
                FinancialAdjustment.status == "APPROVED",
            )
        )
    ).all()
    debit_adj = sum((Decimal(str(a)) for t, a in adj_rows if t == "DEBIT"), Decimal("0.00"))
    credit_adj = sum((Decimal(str(a)) for t, a in adj_rows if t == "CREDIT"), Decimal("0.00"))
    amount_due = (Decimal(str(invoice.total_amount)) + debit_adj - credit_adj).quantize(Decimal("0.01"))

    alloc_sum = (
        await db.execute(
            select(func.coalesce(func.sum(PaymentAllocation.amount), 0)).where(
                PaymentAllocation.invoice_id == invoice.id,
                PaymentAllocation.status == "ACTIVE",
            )
        )
    ).scalar_one()
    amount_paid = Decimal(str(alloc_sum)).quantize(Decimal("0.01"))
    outstanding = max(Decimal("0.00"), amount_due - amount_paid).quantize(Decimal("0.01"))

    return {
        "total_amount": Decimal(str(invoice.total_amount)).quantize(Decimal("0.01")),
        "debit_adjustments": debit_adj,
        "credit_adjustments": credit_adj,
        "amount_due": amount_due,
        "amount_paid": amount_paid,
        "outstanding": outstanding,
    }


async def refresh_invoice_status(db: AsyncSession, invoice: Invoice) -> dict[str, Decimal]:
    fin = await compute_invoice_financials(db, invoice)
    if invoice.status not in ("DRAFT", "VOID"):
        if fin["outstanding"] <= Decimal("0.00") and fin["amount_due"] > Decimal("0.00"):
            invoice.status = "PAID"
        elif fin["amount_paid"] > Decimal("0.00"):
            invoice.status = "PARTIALLY_PAID"
        else:
            invoice.status = "ISSUED"
        await db.flush()
    return fin


async def compute_student_credit(db: AsyncSession, student_id: uuid.UUID, currency: str = "USD") -> Decimal:
    """Student credit = posted payments - active allocations - approved/completed refunds (BR-FIN-008)."""
    posted_sum = (
        await db.execute(
            select(func.coalesce(func.sum(Payment.amount), 0)).where(
                Payment.student_id == student_id,
                Payment.currency == currency,
                Payment.status == "POSTED",
            )
        )
    ).scalar_one()

    alloc_sum = (
        await db.execute(
            select(func.coalesce(func.sum(PaymentAllocation.amount), 0))
            .join(Payment, Payment.id == PaymentAllocation.payment_id)
            .where(
                Payment.student_id == student_id,
                Payment.currency == currency,
                Payment.status == "POSTED",
                PaymentAllocation.status == "ACTIVE",
            )
        )
    ).scalar_one()

    refund_sum = (
        await db.execute(
            select(func.coalesce(func.sum(Refund.amount), 0)).where(
                Refund.student_id == student_id,
                Refund.currency == currency,
                Refund.status.in_(["APPROVED", "COMPLETED"]),
            )
        )
    ).scalar_one()

    credit = Decimal(str(posted_sum)) - Decimal(str(alloc_sum)) - Decimal(str(refund_sum))
    return max(Decimal("0.00"), credit).quantize(Decimal("0.01"))


async def post_double_entry_journal(
    db: AsyncSession,
    *,
    school_id: uuid.UUID,
    reference_type: str,
    reference_id: uuid.UUID | None,
    description: str,
    lines: list[dict[str, Any]],
    currency: str = "USD",
    entry_date: date | None = None,
    posted_by: uuid.UUID | None = None,
) -> JournalEntry:
    total_dr = sum((Decimal(str(l.get("debit", 0))) for l in lines), Decimal("0.00"))
    total_cr = sum((Decimal(str(l.get("credit", 0))) for l in lines), Decimal("0.00"))
    if total_dr != total_cr or total_dr <= Decimal("0.00"):
        unprocessable(
            "JOURNAL_UNBALANCED",
            f"Double-entry journal must balance: debit={total_dr}, credit={total_cr}",
        )

    entry_no = await next_document_number(db, school_id, "JOURNAL")
    je = JournalEntry(
        school_id=school_id,
        entry_number=entry_no,
        entry_date=entry_date or date.today(),
        reference_type=reference_type,
        reference_id=reference_id,
        description=description,
        currency=currency,
        posted_by=posted_by,
    )
    db.add(je)
    await db.flush()

    for l in lines:
        db.add(
            JournalLine(
                journal_entry_id=je.id,
                account_code=l["account_code"],
                account_name=l["account_name"],
                debit=Decimal(str(l.get("debit", 0))).quantize(Decimal("0.01")),
                credit=Decimal(str(l.get("credit", 0))).quantize(Decimal("0.01")),
                memo=l.get("memo"),
            )
        )
    await db.flush()
    return je
