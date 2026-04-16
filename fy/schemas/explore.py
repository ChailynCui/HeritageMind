from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProjectItemResponse(BaseModel):
    id: int
    project_seq: int | None = Field(default=None, alias="projectSeq")
    project_code: str = Field(alias="projectCode")
    name: str
    title: str | None = None
    category: str
    publish_time: str | None = Field(default=None, alias="publishTime")
    type: str | None = None
    region: str | None = None
    declare_area: str | None = Field(default=None, alias="declareArea")
    protect_unit: str | None = Field(default=None, alias="protectUnit")
    image: str | None = None
    related_news_count: int = Field(alias="relatedNewsCount")
    related_news_json: str | None = Field(default=None, alias="relatedNewsJson")
    view_count: int = Field(alias="viewCount")
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True,
    )


class ProjectListResponse(BaseModel):
    list: list[ProjectItemResponse]
    total: int
    has_more: bool = Field(alias="hasMore")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True,
    )


class RelatedNewsItem(BaseModel):
    title: str
    url: str


class ProjectDetailResponse(BaseModel):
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
    related_news_count: int
    related_news: list[RelatedNewsItem]
    is_favorited: bool
    approved_corrector_names: list[str]



class AssociationProjectItem(BaseModel):
    id: int
    name: str
    image: str | None = None
    category: str
    region: str | None = None


class ProjectStoryItem(BaseModel):
    id: int
    content: str
    publisher_name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RecordProjectViewRequest(BaseModel):
    user_id: int = Field(ge=1)


class RecordProjectViewData(BaseModel):
    project_id: int
    user_id: int


class TimelineItem(BaseModel):
    id: int
    event_time: str
    event_content: str
    source_url: str | None = None


class ProjectTimelineResponse(BaseModel):
    project_id: int
    timeline: list[TimelineItem]
