from datetime import datetime

from pydantic import BaseModel, Field


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=2000)
    parent_comment_id: str | None = None


class CommentOut(BaseModel):
    id: str
    content: str
    bug_report_id: str
    author_id: str
    parent_comment_id: str | None
    created_at: datetime

    class Config:
        from_attributes = True
