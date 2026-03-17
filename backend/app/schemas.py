from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

StatusLiteral = Literal["Maybe Apply", "Applied", "Interviewing", "Offer", "Rejected"]
AIActionLiteral = Literal[
    "add_application",
    "update_application",
    "list_applications",
    "append_notes",
]


class ApplicationCreate(BaseModel):
    company: str = Field(min_length=1, max_length=255)
    job_title: str = Field(min_length=1, max_length=255)
    date_applied: str | None = None
    status: StatusLiteral = "Maybe Apply"
    link: str | None = None
    notes: str | None = None


class ApplicationUpdate(BaseModel):
    company: str | None = Field(default=None, min_length=1, max_length=255)
    job_title: str | None = Field(default=None, min_length=1, max_length=255)
    date_applied: str | None = None
    status: StatusLiteral | None = None
    link: str | None = None
    notes: str | None = None


class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    job_title: str
    date_applied: str | None
    status: StatusLiteral
    link: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime


class ResumeCreate(BaseModel):
    content: str = Field(min_length=1)


class ResumeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    created_at: datetime


class ResumeInsightOut(BaseModel):
    id: int
    resume_id: int
    summary: str
    feedback: list[str]
    ats_issues: list[str]
    rewrite_suggestions: list[str]
    ideal_job_types: list[str]
    created_at: datetime


class ResumeReviewRequest(BaseModel):
    prompt: str | None = None


class ResumeReviewResponse(BaseModel):
    summary: str
    feedback: list[str]
    ats_issues: list[str]
    rewrite_suggestions: list[str]
    ideal_job_types: list[str]
    mock_mode: bool


class ResumeUploadResponse(BaseModel):
    resume: ResumeOut
    insights: ResumeReviewResponse


class JobIntakeRequest(BaseModel):
    job_text: str = ""
    url: str | None = None


class JobIntakeResponse(BaseModel):
    company: str
    title: str
    key_skills: list[str]
    seniority: str
    location_remote: str
    match_score: int
    match_notes: str
    suggested_notes: str
    mock_mode: bool


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class AIAction(BaseModel):
    action: AIActionLiteral
    payload: dict[str, Any] = Field(default_factory=dict)


class AIChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1)


class AIChatResponse(BaseModel):
    message: str
    proposed_action: AIAction | None = None
    mock_mode: bool


class ApplyActionRequest(BaseModel):
    proposal: AIAction


class ApplyActionResponse(BaseModel):
    action: AIActionLiteral
    result: Any
