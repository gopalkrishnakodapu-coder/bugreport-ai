import json
from datetime import datetime

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.models.bug_report import BugReport, Severity, Status
from app.models.user import User
from app.schemas.bug_report import BugReportCreate, BugReportOut, BugReportUpdate, DashboardStats
from app.services.file_service import save_upload

router = APIRouter(prefix="/api/reports", tags=["Bug Reports"])


@router.post("", response_model=BugReportOut, status_code=201)
def create_report(
    payload_json: str = Form(..., alias="payload"),
    screenshot: UploadFile | None = File(None),
    log_file: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Multipart endpoint: `payload` is a JSON string matching BugReportCreate,
    with optional screenshot/log_file attachments.
    """
    data = BugReportCreate.model_validate(json.loads(payload_json))

    screenshot_path = save_upload(screenshot, "screenshots") if screenshot else None
    log_path = save_upload(log_file, "logs") if log_file else None

    report = BugReport(
        **data.model_dump(),
        screenshot_path=screenshot_path,
        log_file_path=log_path,
        reporter_id=current_user.id,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.get("", response_model=list[BugReportOut])
def list_reports(
    search: str | None = None,
    severity: Severity | None = None,
    status_filter: Status | None = None,
    module: str | None = None,
    reporter_id: str | None = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(BugReport)

    if search:
        like = f"%{search}%"
        query = query.filter(or_(BugReport.title.ilike(like), BugReport.description.ilike(like)))
    if severity:
        query = query.filter(BugReport.severity == severity)
    if status_filter:
        query = query.filter(BugReport.status == status_filter)
    if module:
        query = query.filter(BugReport.module.ilike(f"%{module}%"))
    if reporter_id:
        query = query.filter(BugReport.reporter_id == reporter_id)

    return query.order_by(BugReport.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/dashboard", response_model=DashboardStats)
def dashboard_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    all_reports = db.query(BugReport).all()
    recent = (
        db.query(BugReport).order_by(BugReport.created_at.desc()).limit(5).all()
    )
    return DashboardStats(
        total_reports=len(all_reports),
        critical=sum(1 for r in all_reports if r.severity == Severity.CRITICAL),
        high=sum(1 for r in all_reports if r.severity == Severity.HIGH),
        medium=sum(1 for r in all_reports if r.severity == Severity.MEDIUM),
        low=sum(1 for r in all_reports if r.severity == Severity.LOW),
        open=sum(1 for r in all_reports if r.status == Status.OPEN),
        in_progress=sum(1 for r in all_reports if r.status == Status.IN_PROGRESS),
        resolved=sum(1 for r in all_reports if r.status == Status.RESOLVED),
        closed=sum(1 for r in all_reports if r.status == Status.CLOSED),
        recent_reports=recent,
    )


@router.get("/{report_id}", response_model=BugReportOut)
def get_report(report_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = db.query(BugReport).filter(BugReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.patch("/{report_id}", response_model=BugReportOut)
def update_report(
    report_id: str,
    payload: BugReportUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = db.query(BugReport).filter(BugReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(report, field, value)
    db.commit()
    db.refresh(report)
    return report


@router.delete("/{report_id}", status_code=204)
def delete_report(report_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = db.query(BugReport).filter(BugReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    db.delete(report)
    db.commit()


@router.post("/{report_id}/archive", response_model=BugReportOut)
def archive_report(report_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = db.query(BugReport).filter(BugReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    report.status = Status.ARCHIVED
    db.commit()
    db.refresh(report)
    return report


@router.post("/{report_id}/restore", response_model=BugReportOut)
def restore_report(report_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = db.query(BugReport).filter(BugReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    report.status = Status.OPEN
    db.commit()
    db.refresh(report)
    return report


@router.post("/{report_id}/duplicate", response_model=BugReportOut, status_code=201)
def duplicate_report(report_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    original = db.query(BugReport).filter(BugReport.id == report_id).first()
    if not original:
        raise HTTPException(status_code=404, detail="Report not found")
    copy = BugReport(
        title=f"{original.title} (copy)",
        description=original.description,
        steps_to_reproduce=original.steps_to_reproduce,
        expected_behavior=original.expected_behavior,
        actual_behavior=original.actual_behavior,
        browser=original.browser,
        operating_system=original.operating_system,
        device=original.device,
        software_version=original.software_version,
        module=original.module,
        severity=original.severity,
        priority=original.priority,
        reporter_id=current_user.id,
    )
    db.add(copy)
    db.commit()
    db.refresh(copy)
    return copy


@router.get("/{report_id}/export/{fmt}")
def export_report(report_id: str, fmt: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = db.query(BugReport).filter(BugReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if fmt == "json":
        data = BugReportOut.model_validate(report).model_dump(mode="json")
        return Response(
            content=json.dumps(data, indent=2),
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=bug-{report.bug_number}.json"},
        )

    if fmt == "markdown":
        md = _report_to_markdown(report)
        return Response(
            content=md,
            media_type="text/markdown",
            headers={"Content-Disposition": f"attachment; filename=bug-{report.bug_number}.md"},
        )

    if fmt == "pdf":
        pdf_bytes = _report_to_pdf(report)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=bug-{report.bug_number}.pdf"},
        )

    raise HTTPException(status_code=400, detail="Format must be one of: json, markdown, pdf")


def _report_to_markdown(report: BugReport) -> str:
    return f"""# Bug Report #{report.bug_number}: {report.ai_title or report.title}

**Status:** {report.status.value} | **Severity:** {report.severity.value} | **Priority:** {report.priority.value}
**Reported:** {report.created_at.isoformat()}

## Description
{report.ai_description or report.description}

## Steps to Reproduce
{report.steps_to_reproduce}

## Expected Behavior
{report.expected_behavior}

## Actual Behavior
{report.actual_behavior}

## Environment
- Browser: {report.browser or 'N/A'}
- OS: {report.operating_system or 'N/A'}
- Device: {report.device or 'N/A'}
- Version: {report.software_version or 'N/A'}
- Module: {report.module or 'N/A'}

## AI Analysis
- **Root Cause:** {report.ai_root_cause or 'Not yet analyzed'}
- **Suggested Fix:** {report.ai_suggested_fix or 'N/A'}
- **Suggested Action:** {report.ai_suggested_action or 'N/A'}
- **Regression Risk:** {report.ai_regression_risk or 'N/A'}
- **Confidence:** {report.ai_confidence_score if report.ai_confidence_score is not None else 'N/A'}

## Test Cases
{chr(10).join(f'- {tc}' for tc in (report.ai_test_cases or []))}
"""


def _report_to_pdf(report: BugReport) -> bytes:
    """Generates a simple, clean PDF using reportlab-free pure Python
    (fpdf2 kept out of requirements to stay lightweight — using a minimal
    HTML->PDF-less approach here). For production, swap in WeasyPrint or
    ReportLab for richer styling."""
    from io import BytesIO

    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import cm
        from reportlab.pdfgen import canvas
    except ImportError:
        # Fallback: return markdown as bytes so export still works even if
        # reportlab isn't installed (see requirements.txt to enable real PDFs).
        return _report_to_markdown(report).encode("utf-8")

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 2 * cm

    def line(text: str, size=10, gap=14):
        nonlocal y
        c.setFont("Helvetica", size)
        for chunk in [text[i : i + 100] for i in range(0, len(text), 100)] or [""]:
            c.drawString(2 * cm, y, chunk)
            y -= gap
            if y < 2 * cm:
                c.showPage()
                y = height - 2 * cm

    c.setFont("Helvetica-Bold", 16)
    c.drawString(2 * cm, y, f"Bug Report #{report.bug_number}")
    y -= 30
    line(f"Title: {report.ai_title or report.title}", 12)
    line(f"Status: {report.status.value}  Severity: {report.severity.value}  Priority: {report.priority.value}")
    line(f"Reported: {report.created_at.isoformat()}")
    line("")
    line("Description:", 12)
    line(report.ai_description or report.description)
    line("")
    line("Root Cause:", 12)
    line(report.ai_root_cause or "Not yet analyzed")
    line("")
    line("Suggested Fix:", 12)
    line(report.ai_suggested_fix or "N/A")
    c.save()
    buffer.seek(0)
    return buffer.read()
