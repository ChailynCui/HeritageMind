from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AiGenerateRequest(BaseModel):
    user_id: int = Field(ge=1)
    project_id: int = Field(ge=1)
    generation_style: str = Field(min_length=1)
    prompt: str = Field(default="")
    source_content: str | None = None
    max_chars: int | None = Field(default=None, ge=1)


class AiGenerateData(BaseModel):
    generated_content: str
    provider: str
    generation_style: str


class SaveGeneratedContentRequest(BaseModel):
    user_id: int = Field(ge=1)
    project_id: int = Field(ge=1)
    generation_type: str | None = Field(default=None, max_length=100)
    content: str = Field(min_length=1)


class SavedGeneratedContentData(BaseModel):
    content_id: int
    user_id: int
    project_id: int
    content: str
    generation_type: str | None
    created_at: datetime
    updated_at: datetime


class GeneratedContentListItem(BaseModel):
    content_id: int
    project_id: int
    project_name: str
    generation_type: str | None
    content: str
    created_at: datetime
    updated_at: datetime


class GeneratedContentListResponse(BaseModel):
    list: list[GeneratedContentListItem]
    total: int
    has_more: bool = Field(alias="hasMore")

    model_config = ConfigDict(populate_by_name=True)


ChatRole = Literal["user", "assistant"]


class ChatMessageItem(BaseModel):
    role: ChatRole
    content: str = Field(min_length=1)


class AiChatRequest(BaseModel):
    messages: list[ChatMessageItem] = Field(min_length=1)
    project_id: int | None = Field(default=None, ge=1)
    use_rag: bool = True
    top_k: int = Field(default=3, ge=1, le=5)
    use_web_search: bool = False
    web_search_top_k: int = Field(default=3, ge=1, le=5)


class AiChatSourceItem(BaseModel):
    source_type: Literal["project", "web"]
    title: str
    url: str | None = None
    project_id: int | None = None
    project_name: str | None = None
    category: str | None = None
    region: str | None = None
    publish_time: str | None = None
    snippet: str


class AiChatData(BaseModel):
    reply: str
    provider: str
    sources: list[AiChatSourceItem] = Field(default_factory=list)
