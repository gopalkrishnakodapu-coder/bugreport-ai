from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.models.bug_report import Severity, Status


class BugReportCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str
    steps_to_reproduce: str
    expected_behavior: str
    actual_behavior: str
    browser: str | None = None
    operating_system: str | None = None
    device: str | None = None
    software_version: str | None = None
    module: str | None = None
    severity: Severity = Severity.MEDIUM
    priority: Severity = Severity.MEDIUM


class BugReportUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    severity: Severity | None = None
    priority: Severity | None = None
    status: Status | None = None
    assigned_to_id: str | None = None


class AIAnalysisOut(BaseModel):
    ai_title: str | None
    ai_description: str | None
    ai_root_cause: str | None
    ai_suggested_fix: str | None
    ai_suggested_action: str | None
    ai_severity: str | None
    ai_priority: str | None
    ai_confidence_score: float | None
    ai_test_cases: Any | None
    ai_regression_risk: str | None
    ai_vision_findings: Any | None
    ai_log_summary: Any | None
    ai_analyzed_at: datetime | None

    class Config:
        from_attributes = True


class BugReportOut(BaseModel):
    id: str
    bug_number: int
    title: str
    description: str
    steps_to_reproduce: str
    expected_behavior: str
    actual_behavior: str
    browser: str | None
    operating_system: str | None
    device: str | None
    software_version: str | None
    module: str | None
    severity: Severity
    priority: Severity
    status: Status
    screenshot_path: str | None
    log_file_path: str | None
    reporter_id: str
    assigned_to_id: str | None
    created_at: datetime
    updated_at: datetime
    ai: AIAnalysisOut | None = None

    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    total_reports: int
    critical: int
    high: int
    medium: int
    low: int
    open: int
    in_progress: int
    resolved: int
    closed: int
    recent_reports: list[BugReportOut]
