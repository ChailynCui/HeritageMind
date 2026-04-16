from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RelatedNewsItemIn(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    url: str = Field(min_length=1, max_length=1024)

    @field_validator("title", "url")
    @classmethod
    def strip_required_text(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("字段不能为空")
        return s


class ProjectCreateRequest(BaseModel):
    project_seq: int | None = Field(default=None, ge=1)
    project_code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=100)
    title: str | None = Field(default=None, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    publish_time: str | None = Field(default=None, max_length=50)
    project_type: str | None = Field(default=None, alias="type", max_length=50)
    region: str | None = Field(default=None, max_length=100)
    declare_area: str | None = Field(default=None, max_length=255)
    protect_unit: str | None = Field(default=None, max_length=255)
    image: str | None = Field(default=None, max_length=255)
    content: str = Field(min_length=1, max_length=65535)
    related_news_count: int = Field(ge=0)
    related_news: list[RelatedNewsItemIn] = Field(default_factory=list)

    @field_validator(
        "project_code",
        "name",
        "category",
        "content",
        mode="before",
    )
    @classmethod
    def strip_required_fields(cls, v: str) -> str:
        if not isinstance(v, str):
            return v
        s = v.strip()
        if not s:
            raise ValueError("字段不能为空")
        return s

    @field_validator(
        "title",
        "publish_time",
        "project_type",
        "region",
        "declare_area",
        "protect_unit",
        "image",
        mode="before",
    )
    @classmethod
    def strip_optional_fields(cls, v: str | None) -> str | None:
        if v is None:
            return None
        s = v.strip()
        return s or None


class CreateProjectData(BaseModel):
    project_id: int


class ProjectUpdateRequest(BaseModel):
    project_seq: int | None = Field(default=None, ge=1)
    project_code: str | None = Field(default=None, min_length=1, max_length=50)
    name: str | None = Field(default=None, min_length=1, max_length=100)
    title: str | None = Field(default=None, max_length=100)
    category: str | None = Field(default=None, min_length=1, max_length=50)
    publish_time: str | None = Field(default=None, max_length=50)
    project_type: str | None = Field(default=None, alias="type", max_length=50)
    region: str | None = Field(default=None, max_length=100)
    declare_area: str | None = Field(default=None, max_length=255)
    protect_unit: str | None = Field(default=None, max_length=255)
    image: str | None = Field(default=None, max_length=255)
    content: str | None = Field(default=None, min_length=1, max_length=65535)
    related_news_count: int | None = Field(default=None, ge=0)
    related_news: list[RelatedNewsItemIn] | None = None

    @field_validator(
        "project_code",
        "name",
        "category",
        "content",
        mode="before",
    )
    @classmethod
    def strip_optional_required_like_fields(cls, v: str | None) -> str | None:
        if v is None:
            return None
        s = v.strip()
        return s or None

    @field_validator(
        "title",
        "publish_time",
        "project_type",
        "region",
        "declare_area",
        "protect_unit",
        "image",
        mode="before",
    )
    @classmethod
    def strip_optional_text_fields(cls, v: str | None) -> str | None:
        if v is None:
            return None
        s = v.strip()
        return s or None


class AdminCorrectionListItem(BaseModel):
    id: int
    project_id: int
    project_name: str
    content: str
    user_name: str
    status: int
    reject_reason: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminCorrectionsResponseData(BaseModel):
    total: int
    page: int
    size: int
    items: list[AdminCorrectionListItem]


class CorrectionReviewRequest(BaseModel):
    status: Literal[1, 2]
    reject_reason: str | None = Field(default=None, max_length=255)

    @field_validator("reject_reason", mode="before")
    @classmethod
    def strip_reject_reason(cls, v: str | None) -> str | None:
        if v is None:
            return None
        s = v.strip()
        return s or None


class AdminStoryListItem(BaseModel):
    id: int
    project_id: int
    project_name: str
    content: str
    user_name: str
    is_public: int
    status: int
    reject_reason: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminStoriesResponseData(BaseModel):
    total: int
    page: int
    size: int
    items: list[AdminStoryListItem]


class StoryReviewRequest(BaseModel):
    action: Literal[1, 2]
    reject_reason: str | None = Field(default=None, max_length=255)

    @field_validator("reject_reason", mode="before")
    @classmethod
    def strip_reject_reason(cls, v: str | None) -> str | None:
        if v is None:
            return None
        s = v.strip()
        return s or None


class TimelineUpsertItem(BaseModel):
    event_time: str = Field(min_length=1, max_length=100)
    event_content: str = Field(min_length=1, max_length=500)
    source_url: str | None = Field(default=None, max_length=500)

    @field_validator("event_time", "event_content", mode="before")
    @classmethod
    def strip_required_text(cls, v: str) -> str:
        if not isinstance(v, str):
            return v
        s = v.strip()
        if not s:
            raise ValueError("字段不能为空")
        return s

    @field_validator("source_url", mode="before")
    @classmethod
    def strip_optional_text(cls, v: str | None) -> str | None:
        if v is None:
            return None
        s = v.strip()
        return s or None


class UpdateProjectTimelineRequest(BaseModel):
    timeline: list[TimelineUpsertItem] = Field(default_factory=list)


class TimelineItemWithId(BaseModel):
    id: int
    event_time: str
    event_content: str
    source_url: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProjectTimelineResponse(BaseModel):
    project_id: int
    timeline: list[TimelineItemWithId]
