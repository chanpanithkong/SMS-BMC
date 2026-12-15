import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin, VersionedMixin, utcnow


class FeeCategory(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "fee_categories"
    __table_args__ = (
        UniqueConstraint("school_id", "code", name="uq_fee_cat_code"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(30), nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    name_km: Mapped[str | None] = mapped_column(String(120), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class FeeStructure(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "fee_structures"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("academic_years.id", ondelete="RESTRICT"), nullable=False)
    grade_level_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("grade_levels.id", ondelete="SET NULL"), nullable=True)
    class_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("classes.id", ondelete="SET NULL"), nullable=True)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[str] = mapped_column(String(25), default="DRAFT", nullable=False)  # DRAFT, PENDING_APPROVAL, ACTIVE, RETIRED
    approved_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class FeeItem(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "fee_items"

    fee_structure_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("fee_structures.id", ondelete="CASCADE"), nullable=False, index=True)
    fee_category_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("fee_categories.id", ondelete="RESTRICT"), nullable=False)
    description: Mapped[str] = mapped_column(String(200), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    billing_frequency: Mapped[str] = mapped_column(String(20), default="TERM", nullable=False)  # ONE_OFF, TERM, MONTHLY, ANNUAL
    term_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("terms.id", ondelete="SET NULL"), nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    due_rule: Mapped[Any | None] = mapped_column(JSON, nullable=True)
    is_mandatory: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Concession(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "concessions"
    __table_args__ = (
        UniqueConstraint("school_id", "code", name="uq_concession_code"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(30), nullable=False)
    name: Mapped[str] = mapped_column(String(140), nullable=False)
    concession_type: Mapped[str] = mapped_column(String(20), default="DISCOUNT", nullable=False)  # DISCOUNT, SCHOLARSHIP, WAIVER
    calculation: Mapped[str] = mapped_column(String(20), default="PERCENT", nullable=False)  # PERCENT, FIXED
    value: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str | None] = mapped_column(String(3), nullable=True)
    applicable_categories: Mapped[Any] = mapped_column(JSON, default=list, nullable=False)
    valid_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    valid_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class StudentConcession(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "student_concessions"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    concession_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("concessions.id", ondelete="RESTRICT"), nullable=False)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("academic_years.id", ondelete="RESTRICT"), nullable=False)
    term_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("terms.id", ondelete="SET NULL"), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="REQUESTED", nullable=False)  # REQUESTED, APPROVED, REJECTED, ENDED
    requested_by: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)


class StudentCharge(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "student_charges"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    fee_category_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("fee_categories.id", ondelete="RESTRICT"), nullable=False)
    description: Mapped[str] = mapped_column(String(200), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    invoice_item_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="PENDING", nullable=False)  # PENDING, INVOICED, CANCELLED


class Invoice(Base, UUIDPrimaryKeyMixin, TimestampMixin, VersionedMixin):
    __tablename__ = "invoices"
    __table_args__ = (
        UniqueConstraint("school_id", "invoice_number", name="uq_invoices_number"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    invoice_number: Mapped[str | None] = mapped_column(String(40), nullable=True, index=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    bill_to_guardian_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("guardians.id", ondelete="SET NULL"), nullable=True)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("academic_years.id", ondelete="RESTRICT"), nullable=False)
    term_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("terms.id", ondelete="SET NULL"), nullable=True)
    issue_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    due_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    status: Mapped[str] = mapped_column(String(25), default="DRAFT", nullable=False, index=True)  # DRAFT, ISSUED, PARTIALLY_PAID, PAID, VOID
    void_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    generation_run_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)


class InvoiceItem(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "invoice_items"

    invoice_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    fee_item_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("fee_items.id", ondelete="SET NULL"), nullable=True)
    student_charge_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("student_charges.id", ondelete="SET NULL"), nullable=True)
    fee_category_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("fee_categories.id", ondelete="RESTRICT"), nullable=False)
    description: Mapped[str] = mapped_column(String(220), nullable=False)
    billing_period_key: Mapped[str | None] = mapped_column(String(40), nullable=True, index=True)
    quantity: Mapped[Decimal] = mapped_column(Numeric(8, 2), default=Decimal("1.00"), nullable=False)
    unit_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    concession_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)


class Payment(Base, UUIDPrimaryKeyMixin, TimestampMixin, VersionedMixin):
    __tablename__ = "payments"
    __table_args__ = (
        UniqueConstraint("school_id", "receipt_number", name="uq_payments_receipt"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    receipt_number: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    payer_name: Mapped[str] = mapped_column(String(160), nullable=False)
    payer_guardian_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("guardians.id", ondelete="SET NULL"), nullable=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    payment_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    method: Mapped[str] = mapped_column(String(30), default="CASH", nullable=False)  # CASH, BANK_TRANSFER, KHQR, CARD, CHEQUE
    external_reference: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="POSTED", nullable=False)  # POSTED, REVERSED
    recorded_by: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    idempotency_key: Mapped[str | None] = mapped_column(String(100), unique=True, nullable=True)
    reconciliation_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    receipt_print_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class PaymentAllocation(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "payment_allocations"

    payment_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("payments.id", ondelete="RESTRICT"), nullable=False, index=True)
    invoice_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("invoices.id", ondelete="RESTRICT"), nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="ACTIVE", nullable=False)  # ACTIVE, CANCELLED
    allocated_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    allocated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    cancelled_by_reversal_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)


class PaymentReversal(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "payment_reversals"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    payment_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("payments.id", ondelete="RESTRICT"), unique=True, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    requested_by: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="REQUESTED", nullable=False)  # REQUESTED, APPROVED, REJECTED
    decided_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    decision_note: Mapped[str | None] = mapped_column(Text, nullable=True)


class Refund(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "refunds"
    __table_args__ = (
        UniqueConstraint("school_id", "refund_number", name="uq_refunds_number"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    refund_number: Mapped[str] = mapped_column(String(40), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    method: Mapped[str] = mapped_column(String(30), default="BANK_TRANSFER", nullable=False)
    reference: Mapped[str | None] = mapped_column(String(120), nullable=True)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="REQUESTED", nullable=False)  # REQUESTED, APPROVED, REJECTED, COMPLETED
    requested_by: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class FinancialAdjustment(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "financial_adjustments"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    invoice_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("invoices.id", ondelete="RESTRICT"), nullable=False, index=True)
    adjustment_type: Mapped[str] = mapped_column(String(15), nullable=False)  # CREDIT, DEBIT
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="REQUESTED", nullable=False)  # REQUESTED, APPROVED, REJECTED
    source: Mapped[str] = mapped_column(String(20), default="MANUAL", nullable=False)  # MANUAL, CONCESSION, LATE_FEE
    requested_by: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class JournalEntry(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Double-entry accounting journal for live Trial Balance verification."""
    __tablename__ = "journal_entries"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    entry_number: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    entry_date: Mapped[date] = mapped_column(Date, default=date.today, nullable=False, index=True)
    reference_type: Mapped[str] = mapped_column(String(40), nullable=False)  # INVOICE, PAYMENT, REVERSAL, REFUND, ADJUSTMENT
    reference_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    description: Mapped[str] = mapped_column(String(240), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    posted_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)


class JournalLine(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "journal_lines"

    journal_entry_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("journal_entries.id", ondelete="CASCADE"), nullable=False, index=True)
    account_code: Mapped[str] = mapped_column(String(20), nullable=False)
    account_name: Mapped[str] = mapped_column(String(120), nullable=False)
    debit: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    credit: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0.00"), nullable=False)
    memo: Mapped[str | None] = mapped_column(String(200), nullable=True)
