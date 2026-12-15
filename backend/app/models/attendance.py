import uuid
from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin, VersionedMixin, utcnow


class AttendanceStatus(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "attendance_statuses"
    __table_args__ = (
        UniqueConstraint("school_id", "code", name="uq_att_status_code"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(10), nullable=False)  # P, L, A, E
    label_en: Mapped[str] = mapped_column(String(60), nullable=False)
    label_km: Mapped[str | None] = mapped_column(String(60), nullable=True)
    counts_as_attended: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    counts_as_eligible: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    requires_reason: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    colour: Mapped[str] = mapped_column(String(20), default="success", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class AttendanceSession(Base, UUIDPrimaryKeyMixin, TimestampMixin, VersionedMixin):
    __tablename__ = "attendance_sessions"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    class_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("classes.id", ondelete="RESTRICT"), nullable=False, index=True)
    session_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    session_type: Mapped[str] = mapped_column(String(15), default="DAILY", nullable=False)  # DAILY, LESSON
    timetable_entry_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("timetable_entries.id", ondelete="SET NULL"), nullable=True)
    class_subject_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("class_subjects.id", ondelete="SET NULL"), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="OPEN", nullable=False)  # OPEN, SUBMITTED, LOCKED, CANCELLED
    recorded_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    locked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AttendanceRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "attendance_records"
    __table_args__ = (
        UniqueConstraint("attendance_session_id", "student_id", name="uq_att_session_student"),
    )

    attendance_session_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("attendance_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    enrollment_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("enrollments.id", ondelete="RESTRICT"), nullable=False)
    status_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("attendance_statuses.id", ondelete="RESTRICT"), nullable=False)
    remark: Mapped[str | None] = mapped_column(Text, nullable=True)
    minutes_late: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    excuse_file_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("stored_files.id", ondelete="SET NULL"), nullable=True)


class AttendanceCorrection(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "attendance_corrections"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    attendance_record_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("attendance_records.id", ondelete="RESTRICT"), nullable=False, index=True)
    old_status_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("attendance_statuses.id", ondelete="RESTRICT"), nullable=False)
    new_status_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("attendance_statuses.id", ondelete="RESTRICT"), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    requested_by: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="REQUESTED", nullable=False)  # REQUESTED, APPROVED, REJECTED
    decided_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    decision_note: Mapped[str | None] = mapped_column(Text, nullable=True)
