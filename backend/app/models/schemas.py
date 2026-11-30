"""Pydantic request/response models (API contract)."""
from __future__ import annotations

import re
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

LanguageCode = Literal["kn", "en", "hi"]

_SESSION_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


def _check_session(v: str) -> str:
    if not _SESSION_RE.match(v):
        raise ValueError("session_id must be 8-64 letters, digits, '-' or '_'")
    return v


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    session_id: str
    message: str = Field(min_length=1, max_length=2000)
    language: LanguageCode = "kn"

    check_session_id = field_validator("session_id")(_check_session)

    @field_validator("message")
    @classmethod
    def strip_message(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("message must not be empty")
        return v


class ChatMessageOut(BaseModel):
    id: int
    role: Literal["user", "assistant"]
    content: str
    language: str
    is_emergency: bool
    created_at: str


class ChatResponse(BaseModel):
    reply: ChatMessageOut
    provider: str
    is_emergency: bool


class Language(BaseModel):
    code: LanguageCode
    name: str
    native_name: str
    speech_code: str
    greeting: str


class Finding(BaseModel):
    term: str
    explanation: str
    kind: Literal["medicine", "abbreviation", "instruction", "term"]


class PrescriptionResponse(BaseModel):
    extracted_text: str
    extraction_method: str
    findings: list[Finding]
    unclear_lines: list[str]
    explanation: str
    warnings: list[str]
    provider: str


class ReportParameterIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    value: float
    unit: str = Field(default="", max_length=30)
    ref_low: Optional[float] = None
    ref_high: Optional[float] = None


class ReportTextRequest(BaseModel):
    language: LanguageCode = "kn"
    text: Optional[str] = Field(default=None, max_length=20000)
    parameters: list[ReportParameterIn] = Field(default_factory=list, max_length=60)


class ReportParameterOut(BaseModel):
    name: str
    value: float
    unit: str
    ref_low: Optional[float]
    ref_high: Optional[float]
    status: Literal["low", "high", "normal", "no_range"]
    about: str


class ReportResponse(BaseModel):
    parameters: list[ReportParameterOut]
    unparsed_lines: list[str]
    explanation: str
    disclaimer: str
    provider: str
    extracted_text: str = ""


class ReminderIn(BaseModel):
    session_id: str
    kind: Literal["medication", "followup"]
    title: str = Field(min_length=1, max_length=120)
    note: str = Field(default="", max_length=300)
    time_of_day: Optional[str] = None  # HH:MM
    date: Optional[str] = None  # YYYY-MM-DD

    check_session_id = field_validator("session_id")(_check_session)

    @field_validator("time_of_day")
    @classmethod
    def check_time(cls, v: Optional[str]) -> Optional[str]:
        if v and not re.match(r"^([01]\d|2[0-3]):[0-5]\d$", v):
            raise ValueError("time_of_day must be HH:MM (24h)")
        return v or None

    @field_validator("date")
    @classmethod
    def check_date(cls, v: Optional[str]) -> Optional[str]:
        if v and not re.match(r"^\d{4}-\d{2}-\d{2}$", v):
            raise ValueError("date must be YYYY-MM-DD")
        return v or None


class ReminderOut(BaseModel):
    id: int
    kind: str
    title: str
    note: str
    time_of_day: Optional[str]
    date: Optional[str]
    done: bool
    created_at: str


class ReminderPatch(BaseModel):
    done: bool
