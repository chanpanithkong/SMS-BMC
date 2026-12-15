import hashlib
import json
import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, Header, Response
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import Principal, get_scoped_student_ids, require_permission
from app.core.exceptions import conflict, not_found, unprocessable
from app.models.finance import (
    Concession,
    FeeCategory,
    FeeItem,
    FeeStructure,
    FinancialAdjustment,
    Invoice,
    InvoiceItem,
    JournalEntry,
    JournalLine,
    Payment,
    PaymentAllocation,
    PaymentReversal,
    Refund,
    StudentConcession,
)
from app.models.iam import IdempotencyKey, School
from app.models.student import Student
from app.services.domain_service import (
    compute_invoice_financials,
    compute_student_credit,
    enforce_segregation_of_duties,
    next_document_number,
    post_double_entry_journal,
    refresh_invoice_status,
    write_audit_log,
)
from app.services.pdf_service import build_receipt_pdf

router = APIRouter(tags=["Finance, Invoicing, Payments & Double-Entry Accounting"])


class InvoiceItemIn(BaseModel):
    fee_category_id: uuid.UUID
    description: str
    quantity: Decimal = Decimal("1.00")
    unit_amount: Decimal
    concession_amount: Decimal = Decimal("0.00")
    billing_period_key: str | None = None
    fee_item_id: uuid.UUID | None = None


class InvoiceCreate(BaseModel):
    student_id: uuid.UUID
    academic_year_id: uuid.UUID
    term_id: uuid.UUID | None = None
    due_date: date
    currency: str = "USD"
    items: list[InvoiceItemIn]


class VoidInvoiceIn(BaseModel):
    reason: str


class AdjustmentCreate(BaseModel):
    adjustment_type: str  # CREDIT, DEBIT
    amount: Decimal
    reason: str
    source: str = "MANUAL"


class DecisionIn(BaseModel):
    decision: str  # APPROVED, REJECTED
    note: str | None = None


class AllocationIn(BaseModel):
    invoice_id: uuid.UUID
    amount: Decimal


class PaymentCreate(BaseModel):
    student_id: uuid.UUID
    amount: Decimal
    currency: str = "USD"
    payment_date: date = date.today()
    method: str = "CASH"
    external_reference: str | None = None
    payer_name: str
    notes: str | None = None
    auto_allocate: bool = True
    allocations: list[AllocationIn] = []
    duplicate_confirmation_reason: str | None = None


class ReversalCreate(BaseModel):
    reason: str


class RefundCreate(BaseModel):
    student_id: uuid.UUID
    amount: Decimal
    currency: str = "USD"
    method: str = "BANK_TRANSFER"
    reason: str


@router.get("/fee-structures")
async def list_fee_structures(
    principal: Principal = Depends(require_permission("fee.configure", "invoice.view")),
    db: AsyncSession = Depends(get_db),
):
    structs = (await db.execute(select(FeeStructure).where(FeeStructure.school_id == principal.school_id).order_by(FeeStructure.created_at.desc()))).scalars().all()
    out = []
    for fs in structs:
        items = (await db.execute(select(FeeItem).where(FeeItem.fee_structure_id == fs.id))).scalars().all()
        out.append({
            "id": str(fs.id),
            "name": fs.name,
            "version_no": fs.version_no,
            "status": fs.status,
            "items": [
                {"id": str(i.id), "description": i.description, "amount": float(i.amount), "currency": i.currency, "billing_frequency": i.billing_frequency}
                for i in items
            ],
        })
    return out


@router.get("/fee-categories")
async def list_fee_categories(
    principal: Principal = Depends(require_permission("fee.configure", "invoice.view")),
    db: AsyncSession = Depends(get_db),
):
    rows = (await db.execute(select(FeeCategory).where(FeeCategory.school_id == principal.school_id))).scalars().all()
    return [{"id": str(c.id), "code": c.code, "name_en": c.name_en, "name_km": c.name_km} for c in rows]


@router.get("/invoices")
async def list_invoices(
    student_id: uuid.UUID | None = None,
    status: str | None = None,
    principal: Principal = Depends(require_permission("invoice.view")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Invoice, Student).join(Student, Student.id == Invoice.student_id).where(Invoice.school_id == principal.school_id)
    scoped_ids = await get_scoped_student_ids(db, principal)
    if scoped_ids is not None:
        stmt = stmt.where(Invoice.student_id.in_(scoped_ids or {uuid.uuid4()}))
    if student_id:
        stmt = stmt.where(Invoice.student_id == student_id)
    if status:
        stmt = stmt.where(Invoice.status == status)

    rows = (await db.execute(stmt.order_by(Invoice.created_at.desc()).limit(100))).all()
    out = []
    for inv, stu in rows:
        fin = await compute_invoice_financials(db, inv)
        out.append({
            "id": str(inv.id),
            "invoice_number": inv.invoice_number,
            "student_id": str(stu.id),
            "student_number": stu.student_number,
            "student_name": f"{stu.first_name_en} {stu.last_name_en}",
            "issue_date": str(inv.issue_date) if inv.issue_date else None,
            "due_date": str(inv.due_date),
            "currency": inv.currency,
            "total_amount": float(fin["total_amount"]),
            "amount_due": float(fin["amount_due"]),
            "amount_paid": float(fin["amount_paid"]),
            "outstanding": float(fin["outstanding"]),
            "status": inv.status,
            "is_overdue": inv.status in ("ISSUED", "PARTIALLY_PAID") and inv.due_date < date.today() and fin["outstanding"] > 0,
        })
    return out


@router.post("/invoices", status_code=201)
async def create_invoice(
    body: InvoiceCreate,
    principal: Principal = Depends(require_permission("invoice.manage")),
    db: AsyncSession = Depends(get_db),
):
    if not body.items:
        unprocessable("EMPTY_INVOICE", "Invoice must contain at least one item")

    inv = Invoice(
        school_id=principal.school_id,
        student_id=body.student_id,
        academic_year_id=body.academic_year_id,
        term_id=body.term_id,
        due_date=body.due_date,
        currency=body.currency,
        status="DRAFT",
    )
    db.add(inv)
    await db.flush()

    total = Decimal("0.00")
    for it in body.items:
        line_total = (it.quantity * it.unit_amount - it.concession_amount).quantize(Decimal("0.01"))
        if line_total < Decimal("0.00"):
            unprocessable("NEGATIVE_LINE", "Invoice line total cannot be negative")
        db.add(
            InvoiceItem(
                invoice_id=inv.id,
                student_id=body.student_id,
                fee_item_id=it.fee_item_id,
                fee_category_id=it.fee_category_id,
                description=it.description,
                billing_period_key=it.billing_period_key,
                quantity=it.quantity,
                unit_amount=it.unit_amount,
                concession_amount=it.concession_amount,
                line_total=line_total,
            )
        )
        total += line_total

    inv.total_amount = total
    await db.commit()
    return {"id": str(inv.id), "status": inv.status, "total_amount": float(inv.total_amount)}


@router.post("/invoices/{invoice_id}/issue")
async def issue_invoice(
    invoice_id: uuid.UUID,
    principal: Principal = Depends(require_permission("invoice.issue")),
    db: AsyncSession = Depends(get_db),
):
    inv = await db.get(Invoice, invoice_id)
    if not inv or inv.school_id != principal.school_id:
        not_found("Invoice")
    if inv.status != "DRAFT":
        conflict("INVALID_STATE", "Only DRAFT invoices can be issued")

    inv.invoice_number = await next_document_number(db, principal.school_id, "INVOICE")
    inv.issue_date = date.today()
    inv.status = "ISSUED"

    await post_double_entry_journal(
        db,
        school_id=principal.school_id,
        reference_type="INVOICE",
        reference_id=inv.id,
        description=f"Invoice {inv.invoice_number} issued",
        currency=inv.currency,
        posted_by=principal.user.id,
        lines=[
            {"account_code": "1200", "account_name": "Accounts Receivable — Tuition", "debit": inv.total_amount, "credit": Decimal("0.00")},
            {"account_code": "4000", "account_name": "Tuition & Academic Fee Revenue", "debit": Decimal("0.00"), "credit": inv.total_amount},
        ],
    )
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="invoice.issue",
        entity_type="invoice",
        entity_id=inv.id,
        changes={"invoice_number": inv.invoice_number, "total_amount": float(inv.total_amount)},
    )
    await db.commit()
    return {"id": str(inv.id), "invoice_number": inv.invoice_number, "status": inv.status}


@router.post("/invoices/{invoice_id}/void")
async def void_invoice(
    invoice_id: uuid.UUID,
    body: VoidInvoiceIn,
    principal: Principal = Depends(require_permission("invoice.void")),
    db: AsyncSession = Depends(get_db),
):
    inv = await db.get(Invoice, invoice_id)
    if not inv or inv.school_id != principal.school_id:
        not_found("Invoice")
    active_alloc = (
        await db.execute(select(func.count()).where(PaymentAllocation.invoice_id == inv.id, PaymentAllocation.status == "ACTIVE"))
    ).scalar_one()
    if active_alloc > 0:
        conflict("HAS_ALLOCATIONS", "Cannot void an invoice with active payment allocations (BR-FIN-003)")

    inv.status = "VOID"
    inv.void_reason = body.reason
    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="invoice.void",
        entity_type="invoice",
        entity_id=inv.id,
        reason=body.reason,
    )
    await db.commit()
    return {"id": str(inv.id), "status": inv.status}


@router.post("/invoices/{invoice_id}/adjustments", status_code=201)
async def request_adjustment(
    invoice_id: uuid.UUID,
    body: AdjustmentCreate,
    principal: Principal = Depends(require_permission("adjustment.request")),
    db: AsyncSession = Depends(get_db),
):
    inv = await db.get(Invoice, invoice_id)
    if not inv or inv.school_id != principal.school_id:
        not_found("Invoice")
    if body.amount <= Decimal("0"):
        unprocessable("INVALID_AMOUNT", "Adjustment amount must be positive")
    adj = FinancialAdjustment(
        school_id=principal.school_id,
        invoice_id=inv.id,
        adjustment_type=body.adjustment_type,
        amount=body.amount,
        reason=body.reason,
        source=body.source,
        requested_by=principal.user.id,
        status="REQUESTED",
    )
    db.add(adj)
    await db.commit()
    return {"id": str(adj.id), "status": adj.status}


@router.post("/adjustments/{adjustment_id}/decision")
async def decide_adjustment(
    adjustment_id: uuid.UUID,
    body: DecisionIn,
    principal: Principal = Depends(require_permission("adjustment.approve")),
    db: AsyncSession = Depends(get_db),
):
    adj = await db.get(FinancialAdjustment, adjustment_id)
    if not adj or adj.school_id != principal.school_id:
        not_found("FinancialAdjustment")
    enforce_segregation_of_duties(adj.requested_by, principal.user.id, "financial adjustment")

    adj.status = body.decision
    adj.approved_by = principal.user.id
    adj.approved_at = datetime.now(timezone.utc)
    inv = await db.get(Invoice, adj.invoice_id)
    if inv and body.decision == "APPROVED":
        await refresh_invoice_status(db, inv)
    await db.commit()
    return {"id": str(adj.id), "status": adj.status}


@router.get("/payments")
async def list_payments(
    student_id: uuid.UUID | None = None,
    principal: Principal = Depends(require_permission("payment.view")),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Payment, Student).join(Student, Student.id == Payment.student_id).where(Payment.school_id == principal.school_id)
    scoped_ids = await get_scoped_student_ids(db, principal)
    if scoped_ids is not None:
        stmt = stmt.where(Payment.student_id.in_(scoped_ids or {uuid.uuid4()}))
    if student_id:
        stmt = stmt.where(Payment.student_id == student_id)

    rows = (await db.execute(stmt.order_by(Payment.payment_date.desc(), Payment.created_at.desc()).limit(100))).all()
    return [
        {
            "id": str(p.id),
            "receipt_number": p.receipt_number,
            "student_id": str(stu.id),
            "student_name": f"{stu.first_name_en} {stu.last_name_en}",
            "payer_name": p.payer_name,
            "amount": float(p.amount),
            "currency": p.currency,
            "payment_date": str(p.payment_date),
            "method": p.method,
            "external_reference": p.external_reference,
            "status": p.status,
        }
        for p, stu in rows
    ]


@router.post("/payments", status_code=201)
async def record_payment(
    body: PaymentCreate,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    principal: Principal = Depends(require_permission("payment.record")),
    db: AsyncSession = Depends(get_db),
):
    if body.amount <= Decimal("0"):
        unprocessable("INVALID_AMOUNT", "Payment amount must be greater than 0")
    if body.payment_date > date.today():
        unprocessable("FUTURE_DATE", "Payment date cannot be in the future")

    req_hash = hashlib.sha256(json.dumps(body.model_dump(mode="json"), sort_keys=True).encode()).hexdigest()

    # BR-FIN-007 / TST-062: Idempotency check
    if idempotency_key:
        existing_idem = (
            await db.execute(
                select(IdempotencyKey).where(IdempotencyKey.user_id == principal.user.id, IdempotencyKey.key == idempotency_key)
            )
        ).scalar_one_or_none()
        if existing_idem:
            if existing_idem.request_hash != req_hash:
                unprocessable("IDEMPOTENCY_MISMATCH", "Idempotency-Key reused with a different request payload")
            return existing_idem.response_body

    # FR-FIN-012 / TST-070: Duplicate external reference warning
    if body.external_reference and not body.duplicate_confirmation_reason:
        dup = (
            await db.execute(
                select(Payment).where(
                    Payment.school_id == principal.school_id,
                    Payment.method == body.method,
                    Payment.external_reference == body.external_reference,
                    Payment.status == "POSTED",
                )
            )
        ).scalar_one_or_none()
        if dup:
            conflict(
                "POSSIBLE_DUPLICATE",
                f"Payment with method {body.method} and reference '{body.external_reference}' already exists ({dup.receipt_number})",
            )

    rct_no = await next_document_number(db, principal.school_id, "RECEIPT")
    pay = Payment(
        school_id=principal.school_id,
        receipt_number=rct_no,
        student_id=body.student_id,
        payer_name=body.payer_name.strip(),
        amount=body.amount.quantize(Decimal("0.01")),
        currency=body.currency,
        payment_date=body.payment_date,
        method=body.method,
        external_reference=body.external_reference,
        notes=body.notes,
        status="POSTED",
        recorded_by=principal.user.id,
        idempotency_key=idempotency_key,
    )
    db.add(pay)
    await db.flush()

    remaining = pay.amount
    alloc_summary = []

    if body.allocations:
        for a in body.allocations:
            inv = (
                await db.execute(select(Invoice).where(Invoice.id == a.invoice_id).with_for_update())
            ).scalar_one_or_none()
            if not inv:
                not_found("Invoice")
            fin = await compute_invoice_financials(db, inv)
            if a.amount > fin["outstanding"] or a.amount > remaining:
                unprocessable("ALLOCATION_EXCEEDS_LIMIT", "Allocation exceeds invoice outstanding or remaining payment amount (BR-FIN-004)")
            db.add(PaymentAllocation(payment_id=pay.id, invoice_id=inv.id, amount=a.amount, status="ACTIVE", allocated_by=principal.user.id))
            remaining -= a.amount
            after = await refresh_invoice_status(db, inv)
            alloc_summary.append({"invoice_id": str(inv.id), "invoice_number": inv.invoice_number, "amount": f"{a.amount:.2f}", "invoice_outstanding_after": f"{after['outstanding']:.2f}"})
    elif body.auto_allocate:
        # FIFO by due_date (TST-063)
        open_invs = (
            await db.execute(
                select(Invoice)
                .where(
                    Invoice.student_id == body.student_id,
                    Invoice.currency == body.currency,
                    Invoice.status.in_(["ISSUED", "PARTIALLY_PAID"]),
                )
                .order_by(Invoice.due_date.asc())
                .with_for_update()
            )
        ).scalars().all()
        for inv in open_invs:
            if remaining <= Decimal("0.00"):
                break
            fin = await compute_invoice_financials(db, inv)
            if fin["outstanding"] <= Decimal("0.00"):
                continue
            alloc_amt = min(remaining, fin["outstanding"]).quantize(Decimal("0.01"))
            db.add(PaymentAllocation(payment_id=pay.id, invoice_id=inv.id, amount=alloc_amt, status="ACTIVE", allocated_by=principal.user.id))
            remaining -= alloc_amt
            after = await refresh_invoice_status(db, inv)
            alloc_summary.append({"invoice_id": str(inv.id), "invoice_number": inv.invoice_number, "amount": f"{alloc_amt:.2f}", "invoice_outstanding_after": f"{after['outstanding']:.2f}"})

    await post_double_entry_journal(
        db,
        school_id=principal.school_id,
        reference_type="PAYMENT",
        reference_id=pay.id,
        description=f"Payment {rct_no} received via {pay.method}",
        currency=pay.currency,
        entry_date=pay.payment_date,
        posted_by=principal.user.id,
        lines=[
            {"account_code": "1010", "account_name": "Cash & Bank Settlements", "debit": pay.amount, "credit": Decimal("0.00")},
            {"account_code": "1200", "account_name": "Accounts Receivable — Tuition", "debit": Decimal("0.00"), "credit": pay.amount},
        ],
    )

    resp_body = {
        "id": str(pay.id),
        "receipt_number": pay.receipt_number,
        "status": pay.status,
        "amount": f"{pay.amount:.2f}",
        "currency": pay.currency,
        "allocations": alloc_summary,
        "unallocated_credit": f"{remaining:.2f}",
        "row_version": pay.row_version,
    }

    if idempotency_key:
        db.add(
            IdempotencyKey(
                user_id=principal.user.id,
                key=idempotency_key,
                endpoint="/api/v1/payments",
                request_hash=req_hash,
                response_status=201,
                response_body=resp_body,
                expires_at=datetime.now(timezone.utc) + timedelta(days=7),
            )
        )

    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="payment.record",
        entity_type="payment",
        entity_id=pay.id,
        changes={"receipt_number": pay.receipt_number, "amount": float(pay.amount)},
        reason=body.duplicate_confirmation_reason,
    )
    await db.commit()
    return resp_body


@router.get("/payments/{payment_id}/receipt")
async def download_receipt(
    payment_id: uuid.UUID,
    locale: str = "en",
    principal: Principal = Depends(require_permission("payment.view")),
    db: AsyncSession = Depends(get_db),
):
    pay = await db.get(Payment, payment_id)
    if not pay or pay.school_id != principal.school_id:
        not_found("Payment")
    stu = await db.get(Student, pay.student_id)
    school = await db.get(School, principal.school_id)
    allocs = (
        await db.execute(
            select(PaymentAllocation, Invoice)
            .join(Invoice, Invoice.id == PaymentAllocation.invoice_id)
            .where(PaymentAllocation.payment_id == pay.id)
        )
    ).all()

    is_copy = pay.receipt_print_count > 0
    pay.receipt_print_count += 1
    await db.commit()

    pdf_bytes = build_receipt_pdf(
        school_name=school.name_en if school else "BMC International School",
        receipt_number=pay.receipt_number,
        payment_date=str(pay.payment_date),
        student_name=f"{stu.first_name_en} {stu.last_name_en}" if stu else "-",
        student_number=stu.student_number if stu else "-",
        payer_name=pay.payer_name,
        method=pay.method,
        amount=f"{pay.amount:.2f}",
        currency=pay.currency,
        status=pay.status,
        allocations=[{"invoice_number": inv.invoice_number, "amount": f"{a.amount:.2f}", "status": a.status} for a, inv in allocs],
        is_copy=is_copy,
        locale=locale,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="receipt-{pay.receipt_number}-{locale}.pdf"'},
    )


@router.post("/payments/{payment_id}/reversal-requests", status_code=201)
async def request_payment_reversal(
    payment_id: uuid.UUID,
    body: ReversalCreate,
    principal: Principal = Depends(require_permission("payment.reverse.request")),
    db: AsyncSession = Depends(get_db),
):
    pay = await db.get(Payment, payment_id)
    if not pay or pay.school_id != principal.school_id:
        not_found("Payment")
    if pay.status == "REVERSED":
        conflict("ALREADY_REVERSED", "Payment has already been reversed")

    existing = (await db.execute(select(PaymentReversal).where(PaymentReversal.payment_id == pay.id))).scalar_one_or_none()
    if existing:
        conflict("REVERSAL_EXISTS", "A reversal request already exists for this payment")

    rev = PaymentReversal(
        school_id=principal.school_id,
        payment_id=pay.id,
        reason=body.reason,
        requested_by=principal.user.id,
        status="REQUESTED",
    )
    db.add(rev)
    await db.commit()
    return {"id": str(rev.id), "status": rev.status}


@router.post("/payment-reversals/{reversal_id}/decision")
async def decide_payment_reversal(
    reversal_id: uuid.UUID,
    body: DecisionIn,
    principal: Principal = Depends(require_permission("payment.reverse.approve")),
    db: AsyncSession = Depends(get_db),
):
    rev = await db.get(PaymentReversal, reversal_id)
    if not rev or rev.school_id != principal.school_id:
        not_found("PaymentReversal")
    # BR-FIN-009 / TST-065: Segregation of duties
    enforce_segregation_of_duties(rev.requested_by, principal.user.id, "payment reversal")

    rev.status = body.decision
    rev.decided_by = principal.user.id
    rev.decided_at = datetime.now(timezone.utc)
    rev.decision_note = body.note

    # TST-064: Atomic reversal cancels allocations & restores invoice outstanding + posts reversing journal
    if body.decision == "APPROVED":
        pay = await db.get(Payment, rev.payment_id)
        if pay:
            pay.status = "REVERSED"
            allocs = (
                await db.execute(select(PaymentAllocation).where(PaymentAllocation.payment_id == pay.id, PaymentAllocation.status == "ACTIVE"))
            ).scalars().all()
            affected_inv_ids = set()
            for a in allocs:
                a.status = "CANCELLED"
                a.cancelled_by_reversal_id = rev.id
                affected_inv_ids.add(a.invoice_id)
            await db.flush()
            for inv_id in affected_inv_ids:
                inv = await db.get(Invoice, inv_id)
                if inv:
                    await refresh_invoice_status(db, inv)
            await post_double_entry_journal(
                db,
                school_id=principal.school_id,
                reference_type="REVERSAL",
                reference_id=pay.id,
                description=f"Reversal of payment {pay.receipt_number}: {rev.reason}",
                currency=pay.currency,
                posted_by=principal.user.id,
                lines=[
                    {"account_code": "1200", "account_name": "Accounts Receivable — Tuition", "debit": pay.amount, "credit": Decimal("0.00")},
                    {"account_code": "1010", "account_name": "Cash & Bank Settlements", "debit": Decimal("0.00"), "credit": pay.amount},
                ],
            )

    await write_audit_log(
        db,
        school_id=principal.school_id,
        actor_user_id=principal.user.id,
        actor_name=principal.user.display_name,
        actor_roles=principal.roles,
        action="payment.reversal.decision",
        entity_type="payment_reversal",
        entity_id=rev.id,
        changes={"decision": body.decision},
    )
    await db.commit()
    return {"id": str(rev.id), "status": rev.status}


@router.post("/refunds", status_code=201)
async def request_refund(
    body: RefundCreate,
    principal: Principal = Depends(require_permission("refund.request")),
    db: AsyncSession = Depends(get_db),
):
    if body.amount <= Decimal("0"):
        unprocessable("INVALID_AMOUNT", "Refund amount must be positive")
    # BR-FIN-008 / TST-067: Refund cannot exceed available student credit
    credit = await compute_student_credit(db, body.student_id, body.currency)
    if body.amount > credit:
        unprocessable("EXCEEDS_AVAILABLE_CREDIT", f"Refund amount {body.amount} exceeds available student credit {credit} (BR-FIN-008)")

    rfd_no = await next_document_number(db, principal.school_id, "REFUND")
    rfd = Refund(
        school_id=principal.school_id,
        refund_number=rfd_no,
        student_id=body.student_id,
        amount=body.amount.quantize(Decimal("0.01")),
        currency=body.currency,
        method=body.method,
        reason=body.reason,
        requested_by=principal.user.id,
        status="REQUESTED",
    )
    db.add(rfd)
    await db.commit()
    return {"id": str(rfd.id), "refund_number": rfd.refund_number, "status": rfd.status}


@router.post("/refunds/{refund_id}/decision")
async def decide_refund(
    refund_id: uuid.UUID,
    body: DecisionIn,
    principal: Principal = Depends(require_permission("refund.approve")),
    db: AsyncSession = Depends(get_db),
):
    rfd = await db.get(Refund, refund_id)
    if not rfd or rfd.school_id != principal.school_id:
        not_found("Refund")
    enforce_segregation_of_duties(rfd.requested_by, principal.user.id, "refund")
    if body.decision == "APPROVED":
        credit = await compute_student_credit(db, rfd.student_id, rfd.currency)
        if rfd.amount > credit:
            unprocessable("EXCEEDS_AVAILABLE_CREDIT", "Refund exceeds student credit available at approval")
    rfd.status = body.decision
    rfd.approved_by = principal.user.id
    rfd.approved_at = datetime.now(timezone.utc)
    await db.commit()
    return {"id": str(rfd.id), "status": rfd.status}


@router.get("/finance/journal")
async def get_double_entry_journal(
    principal: Principal = Depends(require_permission("report.finance", "invoice.view")),
    db: AsyncSession = Depends(get_db),
):
    entries = (
        await db.execute(
            select(JournalEntry).where(JournalEntry.school_id == principal.school_id).order_by(JournalEntry.entry_date.desc(), JournalEntry.created_at.desc()).limit(100)
        )
    ).scalars().all()
    total_debit = Decimal("0.00")
    total_credit = Decimal("0.00")
    out = []
    for je in entries:
        lines = (await db.execute(select(JournalLine).where(JournalLine.journal_entry_id == je.id))).scalars().all()
        je_dr = sum((Decimal(str(l.debit)) for l in lines), Decimal("0.00"))
        je_cr = sum((Decimal(str(l.credit)) for l in lines), Decimal("0.00"))
        total_debit += je_dr
        total_credit += je_cr
        out.append({
            "id": str(je.id),
            "entry_number": je.entry_number,
            "entry_date": str(je.entry_date),
            "reference_type": je.reference_type,
            "description": je.description,
            "currency": je.currency,
            "debit": float(je_dr),
            "credit": float(je_cr),
            "lines": [
                {"account_code": l.account_code, "account_name": l.account_name, "debit": float(l.debit), "credit": float(l.credit)}
                for l in lines
            ],
        })
    return {
        "trial_balance": {
            "total_debit": float(total_debit),
            "total_credit": float(total_credit),
            "balanced": total_debit == total_credit,
        },
        "entries": out,
    }
