from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from models.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    phone: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    username: Mapped[str] = mapped_column(String(50), nullable=False)
    gender: Mapped[int] = mapped_column(Integer, nullable=False, default=2, comment="0男 1女 2未知性别")
    role: Mapped[int] = mapped_column(Integer, nullable=False, default=0, comment="0普通用户 1管理员")
    status: Mapped[int] = mapped_column(Integer, nullable=False, default=0, comment="0正常 1禁用")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())

    generated_contents: Mapped[list["GeneratedContent"]] = relationship(
        "GeneratedContent",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    favorites: Mapped[list["Favorite"]] = relationship(
        "Favorite",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    corrections: Mapped[list["Correction"]] = relationship(
        "Correction",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    stories: Mapped[list["Story"]] = relationship(
        "Story",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    project_views: Mapped[list["ProjectView"]] = relationship(
        "ProjectView",
        back_populates="user",
        cascade="all, delete-orphan",
    )