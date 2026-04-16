from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class FavoriteProjectItem(BaseModel):
    id: int
    project_seq: int | None = None
    project_code: str
    name: str
    title: str | None = None
    category: str
    publish_time: str | None = None
    type: str | None = None
    region: str | None = None
    declare_area: str | None = None
    protect_unit: str | None = None
    image: str | None = None
    content: str

    model_config = ConfigDict(from_attributes=True)


class UserFavoritesResponseData(BaseModel):
    total: int
    page: int
    size: int
    projects: list[FavoriteProjectItem]


class CorrectionSubmitRequest(BaseModel):
    project_id: int = Field(ge=1)
    content: str = Field(min_length=1, max_length=65535)

    @field_validator("content")
    @classmethod
    def strip_content(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("纠错内容不能为空")
        return s


class CorrectionCreatedData(BaseModel):
    id: int
    project_id: int
    user_id: int
    content: str
    status: int
    reject_reason: str | None
    created_at: datetime
    username: str

    model_config = ConfigDict(from_attributes=True)


class StorySubmitRequest(BaseModel):
    content: str = Field(min_length=1, max_length=65535)
    is_public: Literal[0, 1]

    @field_validator("content")
    @classmethod
    def strip_content(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("故事内容不能为空")
        return s


class StoryCreatedData(BaseModel):
    story_id: int
    project_id: int
    user_id: int
    content: str
    is_public: int
    status: int
    created_at: datetime
    publisher_name: str

    model_config = ConfigDict(from_attributes=True)


class CorrectionListItem(BaseModel):
    id: int
    project_id: int
    project_name: str
    content: str
    status: int
    reject_reason: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserCorrectionsResponseData(BaseModel):
    total: int
    page: int
    size: int
    items: list[CorrectionListItem]


class StoryListItem(BaseModel):
    id: int
    project_id: int
    project_name: str
    content: str
    is_public: int
    status: int
    reject_reason: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserStoriesResponseData(BaseModel):
    total: int
    page: int
    size: int
    items: list[StoryListItem]
