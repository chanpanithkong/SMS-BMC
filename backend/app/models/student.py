import uuid
from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin, VersionedMixin


class Admission(Base, UUIDPrimaryKeyMixin, TimestampMixin, VersionedMixin):
    __tablename__ = "admissions"
    __table_args__ = (
        UniqueConstraint("school_id", "application_number", name="uq_admissions_app_no"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    application_number: Mapped[str] = mapped_column(String(40), nullable=False)
    academic_year_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("academic_years.id", ondelete="RESTRICT"), nullable=False)
    grade_level_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("grade_levels.id", ondelete="RESTRICT"), nullable=False)
    first_name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    first_name_km: Mapped[str | None] = mapped_column(String(100), nullable=True)
    last_name_km: Mapped[str | None] = mapped_column(String(100), nullable=True)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    gender: Mapped[str] = mapped_column(String(20), nullable=False)
    previous_school: Mapped[str | None] = mapped_column(String(200), nullable=True)
    guardian_details: Mapped[Any] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="SUBMITTED", nullable=False, index=True)
    decision_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    decided_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Student(Base, UUIDPrimaryKeyMixin, TimestampMixin, VersionedMixin):
    __tablename__ = "students"
    __table_args__ = (
        UniqueConstraint("school_id", "student_number", name="uq_students_number"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    student_number: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    first_name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    first_name_km: Mapped[str | None] = mapped_column(String(100), nullable=True)
    last_name_km: Mapped[str | None] = mapped_column(String(100), nullable=True)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    gender: Mapped[str] = mapped_column(String(20), nullable=False)
    nationality: Mapped[str | None] = mapped_column(String(60), default="Cambodian", nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    photo_file_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("stored_files.id", ondelete="SET NULL"), nullable=True)
    status: Mapped[str] = mapped_column(String(25), default="REGISTERED", nullable=False, index=True)
    admission_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("admissions.id", ondelete="SET NULL"), unique=True, nullable=True)
    medical_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    special_needs_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    custody_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status_changed_at: Mapped[date | None] = mapped_column(Date, nullable=True)


class Guardian(Base, UUIDPrimaryKeyMixin, TimestampMixin, VersionedMixin):
    __tablename__ = "guardians"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    full_name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    full_name_km: Mapped[str | None] = mapped_column(String(200), nullable=True)
    phone_primary: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    phone_secondary: Mapped[str | None] = mapped_column(String(30), nullable=True)
    email: Mapped[str | None] = mapped_column(String(180), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    occupation: Mapped[str | None] = mapped_column(String(120), nullable=True)
    preferred_language: Mapped[str] = mapped_column(String(5), default="en", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class StudentGuardian(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "student_guardians"
    __table_args__ = (
        UniqueConstraint("student_id", "guardian_id", "valid_from", name="uq_student_guardian_valid"),
    )

    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    guardian_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("guardians.id", ondelete="RESTRICT"), nullable=False, index=True)
    relationship: Mapped[str] = mapped_column(String(30), nullable=False)  # MOTHER, FATHER, LEGAL_GUARDIAN, GRANDPARENT, OTHER
    is_primary_contact: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_emergency_contact: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_financially_responsible: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    portal_access: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    pickup_authorised: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    valid_from: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    valid_to: Mapped[date | None] = mapped_column(Date, nullable=True)


class StudentDocument(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "student_documents"

    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    file_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("stored_files.id", ondelete="RESTRICT"), unique=True, nullable=False)
    document_type: Mapped[str] = mapped_column(String(60), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_sensitive: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    replaces_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("student_documents.id", ondelete="SET NULL"), nullable=True)
