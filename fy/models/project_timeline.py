from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from models.base import Base


class ProjectTimeline(Base):
    __tablename__ = "project_timeline"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    project_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("projects.id"),
        nullable=False,
        comment="对应projects表的id",
    )
    event_time: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="时间，直接存字符串，如2006（第一批）/2025年4月8日",
    )
    event_content: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        comment="事件内容",
    )
    source_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="证据链接",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    project: Mapped["Project"] = relationship("Project", back_populates="timeline")
