"""
Import all models here so Base.metadata is aware of them
when calling Base.metadata.create_all(engine).
"""
from app.db.database import Base  # noqa
from app.models.user import User  # noqa
from app.models.bug_report import BugReport  # noqa
from app.models.comment import Comment  # noqa
