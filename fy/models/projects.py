from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from models.base import Base


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    project_seq: Mapped[int | None] = mapped_column(Integer, nullable=True)
    project_code: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    title: Mapped[str | None] = mapped_column(String(100), nullable=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    publish_time: Mapped[str | None] = mapped_column(String(50), nullable=True)
    type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    region: Mapped[str | None] = mapped_column(String(100), nullable=True)
    declare_area: Mapped[str | None] = mapped_column(String(255), nullable=True)
    protect_unit: Mapped[str | None] = mapped_column(String(255), nullable=True)
    image: Mapped[str | None] = mapped_column(String(255), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    related_news_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    related_news_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    view_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
        server_onupdate=text("CURRENT_TIMESTAMP"),
    )

    generated_contents: Mapped[list["GeneratedContent"]] = relationship(
        "GeneratedContent",
        back_populates="project",
        cascade="all, delete-orphan",
    )
    favorites: Mapped[list["Favorite"]] = relationship(
        "Favorite",
        back_populates="project",
        cascade="all, delete-orphan",
    )
    corrections: Mapped[list["Correction"]] = relationship(
        "Correction",
        back_populates="project",
        cascade="all, delete-orphan",
    )
    stories: Mapped[list["Story"]] = relationship(
        "Story",
        back_populates="project",
        cascade="all, delete-orphan",
    )
    project_views: Mapped[list["ProjectView"]] = relationship(
        "ProjectView",
        back_populates="project",
        cascade="all, delete-orphan",
    )

    timeline: Mapped[list["ProjectTimeline"]] = relationship(
        "ProjectTimeline",
        back_populates="project",
        cascade="all, delete-orphan",
    )