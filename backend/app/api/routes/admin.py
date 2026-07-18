from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db.database import get_db
from app.models.bug_report import BugReport
from app.models.user import User
from app.schemas.bug_report import BugReportOut
from app.schemas.user import UserOut

router = APIRouter(prefix="/api/admin", tags=["Admin"])


@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.patch("/users/{user_id}/deactivate", response_model=UserOut)
def deactivate_user(user_id: str, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
    db.commit()
    db.refresh(user)
    return user


@router.patch("/users/{user_id}/role")
def change_role(user_id: str, role: str, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = role
    db.commit()
    return {"message": f"Role updated to {role}"}


@router.get("/reports", response_model=list[BugReportOut])
def list_all_reports(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return db.query(BugReport).order_by(BugReport.created_at.desc()).all()


@router.delete("/reports/{report_id}", status_code=204)
def admin_delete_report(report_id: str, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    report = db.query(BugReport).filter(BugReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    db.delete(report)
    db.commit()


@router.patch("/reports/{report_id}/assign")
def assign_bug(report_id: str, developer_id: str, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    report = db.query(BugReport).filter(BugReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    developer = db.query(User).filter(User.id == developer_id).first()
    if not developer:
        raise HTTPException(status_code=404, detail="Developer not found")
    report.assigned_to_id = developer_id
    db.commit()
    return {"message": f"Bug #{report.bug_number} assigned to {developer.name}"}
