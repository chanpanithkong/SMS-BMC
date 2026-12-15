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
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin, utcnow


class GradingScale(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "grading_scales"
    __table_args__ = (
        UniqueConstraint("school_id", "name", "version_no", name="uq_grading_scale_ver"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="DRAFT", nullable=False)  # DRAFT, ACTIVE, RETIRED
    pass_mark: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("50.00"), nullable=False)


class GradeBoundary(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "grade_boundaries"

    grading_scale_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("grading_scales.id", ondelete="CASCADE"), nullable=False, index=True)
    min_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    max_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    grade_label_en: Mapped[str] = mapped_column(String(30), nullable=False)
    grade_label_km: Mapped[str | None] = mapped_column(String(60), nullable=True)
    grade_point: Mapped[Decimal | None] = mapped_column(Numeric(4, 2), nullable=True)
    is_pass: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)


class GradingScaleAssignment(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "grading_scale_assignments"
    __table_args__ = (
        UniqueConstraint("academic_year_id", "grade_level_id", name="uq_grade_scale_assign"),
    )

    academic_year_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("academic_years.id", ondelete="RESTRICT"), nullable=False)
    grade_level_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("grade_levels.id", ondelete="RESTRICT"), nullable=False)
    grading_scale_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("grading_scales.id", ondelete="RESTRICT"), nullable=False)


class AssessmentComponent(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "assessment_components"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("academic_years.id", ondelete="RESTRICT"), nullable=False)
    term_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("terms.id", ondelete="RESTRICT"), nullable=False, index=True)
    grade_level_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("grade_levels.id", ondelete="RESTRICT"), nullable=False)
    subject_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("subjects.id", ondelete="SET NULL"), nullable=True)
    name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    name_km: Mapped[str | None] = mapped_column(String(100), nullable=True)
    weight_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    calculation_method: Mapped[str] = mapped_column(String(30), default="AVERAGE_OF_PERCENT", nullable=False)  # SUM_OF_MARKS, AVERAGE_OF_PERCENT
    sort_order: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)


class Assessment(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "assessments"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    class_subject_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("class_subjects.id", ondelete="RESTRICT"), nullable=False, index=True)
    term_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("terms.id", ondelete="RESTRICT"), nullable=False, index=True)
    assessment_component_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("assessment_components.id", ondelete="RESTRICT"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    assessment_date: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    max_score: Mapped[Decimal] = mapped_column(Numeric(7, 2), default=Decimal("100.00"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="ACTIVE", nullable=False)  # ACTIVE, CANCELLED


class StudentScore(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "student_scores"
    __table_args__ = (
        UniqueConstraint("assessment_id", "student_id", name="uq_student_score_pair"),
    )

    assessment_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    enrollment_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("enrollments.id", ondelete="RESTRICT"), nullable=False)
    score: Mapped[Decimal | None] = mapped_column(Numeric(7, 2), nullable=True)
    special_code: Mapped[str | None] = mapped_column(String(10), nullable=True)  # ABS, EXC, INC
    entered_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    entered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class ResultBatch(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "result_batches"
    __table_args__ = (
        UniqueConstraint("class_subject_id", "term_id", name="uq_result_batch_pair"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    class_subject_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("class_subjects.id", ondelete="RESTRICT"), nullable=False, index=True)
    term_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("terms.id", ondelete="RESTRICT"), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), default="DRAFT", nullable=False)  # DRAFT, SUBMITTED, REVIEWED, APPROVED, PUBLISHED
    submitted_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    published_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    current_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    return_reason: Mapped[str | None] = mapped_column(Text, nullable=True)


class StudentSubjectResult(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "student_subject_results"
    __table_args__ = (
        UniqueConstraint("result_batch_id", "student_id", "version_no", name="uq_ssr_batch_stu_ver"),
    )

    result_batch_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("result_batches.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    component_breakdown: Mapped[Any] = mapped_column(JSON, default=list, nullable=False)
    final_percent: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    grade_label_en: Mapped[str] = mapped_column(String(30), nullable=False)
    grade_label_km: Mapped[str | None] = mapped_column(String(60), nullable=True)
    grade_point: Mapped[Decimal | None] = mapped_column(Numeric(4, 2), nullable=True)
    is_pass: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    grading_scale_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("grading_scales.id", ondelete="RESTRICT"), nullable=False)
    rule_snapshot: Mapped[Any] = mapped_column(JSON, default=dict, nullable=False)
    is_current: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class GradeCorrectionRequest(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "grade_correction_requests"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    student_score_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("student_scores.id", ondelete="SET NULL"), nullable=True)
    result_batch_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("result_batches.id", ondelete="RESTRICT"), nullable=False, index=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False)
    old_value: Mapped[str | None] = mapped_column(String(40), nullable=True)
    new_value: Mapped[str] = mapped_column(String(40), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    requested_by: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="REQUESTED", nullable=False)  # REQUESTED, APPROVED, REJECTED
    decided_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    decision_note: Mapped[str | None] = mapped_column(Text, nullable=True)
