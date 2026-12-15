import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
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
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin, utcnow


class Announcement(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "announcements"

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    title_en: Mapped[str] = mapped_column(String(200), nullable=False)
    title_km: Mapped[str | None] = mapped_column(String(200), nullable=True)
    body_en: Mapped[str] = mapped_column(Text, nullable=False)
    body_km: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority: Mapped[str] = mapped_column(String(20), default="NORMAL", nullable=False)  # LOW, NORMAL, HIGH, URGENT
    status: Mapped[str] = mapped_column(String(20), default="DRAFT", nullable=False, index=True)  # DRAFT, SCHEDULED, PUBLISHED, EXPIRED
    publish_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expire_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    author_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)


class AnnouncementAudience(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "announcement_audiences"

    announcement_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("announcements.id", ondelete="CASCADE"), nullable=False, index=True)
    audience_type: Mapped[str] = mapped_column(String(30), default="ALL", nullable=False)  # ALL, STAFF, GUARDIANS, STUDENTS, ROLE, GRADE_LEVEL, CLASS
    audience_ref_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)


class Notification(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "notifications"
    __table_args__ = (
        UniqueConstraint("recipient_user_id", "dedupe_key", name="uq_notif_dedupe"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    recipient_user_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(60), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    link_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    dedupe_key: Mapped[str] = mapped_column(String(200), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class NotificationDelivery(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "notification_deliveries"

    notification_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("notifications.id", ondelete="CASCADE"), nullable=False, index=True)
    channel: Mapped[str] = mapped_column(String(20), nullable=False)  # EMAIL, SMS
    destination: Mapped[str] = mapped_column(String(180), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="QUEUED", nullable=False)  # QUEUED, SENT, DELIVERED, FAILED
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    provider_message_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class DocumentTemplate(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "document_templates"
    __table_args__ = (
        UniqueConstraint("school_id", "template_type", "language", "version_no", name="uq_doc_tpl_ver"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    template_type: Mapped[str] = mapped_column(String(40), nullable=False)  # REPORT_CARD, TRANSCRIPT, ENROLMENT_CERT, COMPLETION_CERT, LEAVING_CERT, RECEIPT, STATEMENT, INVOICE
    language: Mapped[str] = mapped_column(String(5), default="en", nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    html_content: Mapped[str] = mapped_column(Text, nullable=False)
    css_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="DRAFT", nullable=False)  # DRAFT, ACTIVE, RETIRED
    activated_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    activated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class IssuedDocument(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "issued_documents"
    __table_args__ = (
        UniqueConstraint("school_id", "serial_number", name="uq_issued_doc_serial"),
    )

    school_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("schools.id", ondelete="RESTRICT"), nullable=False, index=True)
    serial_number: Mapped[str] = mapped_column(String(50), nullable=False)
    document_type: Mapped[str] = mapped_column(String(40), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("students.id", ondelete="RESTRICT"), nullable=False, index=True)
    template_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("document_templates.id", ondelete="SET NULL"), nullable=True)
    file_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("stored_files.id", ondelete="SET NULL"), nullable=True)
    source_ref: Mapped[Any] = mapped_column(JSON, default=dict, nullable=False)
    verification_code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), default="VALID", nullable=False)  # VALID, SUPERSEDED, REVOKED
    issued_by: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    issued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    revocation_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
