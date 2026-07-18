import enum
import uuid
from datetime import datetime

from sqlalchemy import String, Text, Enum, DateTime, ForeignKey, func, Float, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class Severity(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Status(str, enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"
    ARCHIVED = "archived"


class BugReport(Base):
    __tablename__ = "bug_reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    bug_number: Mapped[int] = mapped_column(autoincrement=True, unique=True)

    # Core submission fields
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    steps_to_reproduce: Mapped[str] = mapped_column(Text, nullable=False)
    expected_behavior: Mapped[str] = mapped_column(Text, nullable=False)
    actual_behavior: Mapped[str] = mapped_column(Text, nullable=False)

    # Environment
    browser: Mapped[str | None] = mapped_column(String(100), nullable=True)
    operating_system: Mapped[str | None] = mapped_column(String(100), nullable=True)
    device: Mapped[str | None] = mapped_column(String(100), nullable=True)
    software_version: Mapped[str | None] = mapped_column(String(50), nullable=True)
    module: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Classification (user-submitted, may be overwritten by AI)
    severity: Mapped[Severity] = mapped_column(Enum(Severity), default=Severity.MEDIUM)
    priority: Mapped[Severity] = mapped_column(Enum(Severity), default=Severity.MEDIUM)
    status: Mapped[Status] = mapped_column(Enum(Status), default=Status.OPEN)

    # Attachments
    screenshot_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    log_file_path: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # AI-generated fields
    ai_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ai_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_root_cause: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_suggested_fix: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_suggested_action: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_severity: Mapped[str | None] = mapped_column(String(20), nullable=True)
    ai_priority: Mapped[str | None] = mapped_column(String(20), nullable=True)
    ai_confidence_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    ai_test_cases: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    ai_regression_risk: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_vision_findings: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    ai_log_summary: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    ai_analyzed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    reporter_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    assigned_to_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    reporter: Mapped["User"] = relationship("User", back_populates="reports", foreign_keys=[reporter_id])
    assignee: Mapped["User | None"] = relationship("User", foreign_keys=[assigned_to_id])
    comments: Mapped[list["Comment"]] = relationship(
        "Comment", back_populates="bug_report", cascade="all, delete-orphan"
    )
