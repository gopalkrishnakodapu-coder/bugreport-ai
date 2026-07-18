from collections import defaultdict

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.models.bug_report import BugReport, Status
from app.models.user import User

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/severity-distribution")
def severity_distribution(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reports = db.query(BugReport).all()
    counts = defaultdict(int)
    for r in reports:
        counts[r.severity.value] += 1
    return [{"severity": k, "count": v} for k, v in counts.items()]


@router.get("/monthly-trends")
def monthly_trends(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reports = db.query(BugReport).all()
    counts = defaultdict(int)
    for r in reports:
        key = r.created_at.strftime("%Y-%m")
        counts[key] += 1
    return [{"month": k, "count": v} for k, v in sorted(counts.items())]


@router.get("/open-vs-closed")
def open_vs_closed(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reports = db.query(BugReport).all()
    open_count = sum(1 for r in reports if r.status in (Status.OPEN, Status.IN_PROGRESS))
    closed_count = sum(1 for r in reports if r.status in (Status.RESOLVED, Status.CLOSED))
    return {"open": open_count, "closed": closed_count}


@router.get("/developer-performance")
def developer_performance(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    reports = db.query(BugReport).filter(BugReport.assigned_to_id.isnot(None)).all()
    counts = defaultdict(lambda: {"assigned": 0, "resolved": 0})
    for r in reports:
        counts[r.assigned_to_id]["assigned"] += 1
        if r.status in (Status.RESOLVED, Status.CLOSED):
            counts[r.assigned_to_id]["resolved"] += 1

    result = []
    for dev_id, stats in counts.items():
        dev = db.query(User).filter(User.id == dev_id).first()
        result.append({
            "developer": dev.name if dev else "Unknown",
            "assigned": stats["assigned"],
            "resolved": stats["resolved"],
        })
    return result
