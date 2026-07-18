from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.models.bug_report import BugReport
from app.models.user import User
from app.schemas.bug_report import BugReportOut
from app.services.ai_service import ai_service
from app.services.file_service import read_file_bytes, read_text_file

router = APIRouter(prefix="/api/ai", tags=["AI Analysis"])


@router.post("/analyze/{report_id}", response_model=BugReportOut)
def analyze_report(report_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Full AI pipeline for a bug report:
      1. If a log file was attached, summarize it first (gives context to the main analysis).
      2. Run the core text analysis (root cause, fix, severity/priority, test cases...).
      3. If a screenshot was attached, run vision analysis for UI defects.
      4. Persist everything back onto the report.
    """
    report = db.query(BugReport).filter(BugReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    log_summary = None
    if report.log_file_path:
        try:
            log_text = read_text_file(report.log_file_path)
            log_summary = ai_service.summarize_logs(log_text)
            report.ai_log_summary = log_summary
        except Exception as e:
            report.ai_log_summary = {"error": f"Could not read/summarize log file: {e}"}

    try:
        analysis = ai_service.analyze_bug_report(
            title=report.title,
            description=report.description,
            steps=report.steps_to_reproduce,
            expected=report.expected_behavior,
            actual=report.actual_behavior,
            browser=report.browser,
            os_name=report.operating_system,
            device=report.device,
            version=report.software_version,
            module=report.module,
            log_summary=log_summary,
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI provider error: {e}")

    report.ai_title = analysis.get("ai_title")
    report.ai_description = analysis.get("ai_description")
    report.ai_root_cause = analysis.get("ai_root_cause")
    report.ai_suggested_fix = analysis.get("ai_suggested_fix")
    report.ai_suggested_action = analysis.get("ai_suggested_action")
    report.ai_severity = analysis.get("ai_severity")
    report.ai_priority = analysis.get("ai_priority")
    report.ai_confidence_score = analysis.get("ai_confidence_score")
    report.ai_test_cases = analysis.get("ai_test_cases")
    report.ai_regression_risk = analysis.get("ai_regression_risk")

    if report.screenshot_path:
        try:
            image_bytes = read_file_bytes(report.screenshot_path)
            mime = "image/png" if report.screenshot_path.endswith(".png") else "image/jpeg"
            report.ai_vision_findings = ai_service.analyze_screenshot(image_bytes, mime)
        except Exception as e:
            report.ai_vision_findings = {"error": f"Could not analyze screenshot: {e}"}

    report.ai_analyzed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(report)
    return report
