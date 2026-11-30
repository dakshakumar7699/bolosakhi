"""Provider abstraction. Every AI backend implements this interface, so the
routes never depend on a specific vendor SDK."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


class AIConfigurationError(RuntimeError):
    """Raised when a live provider is selected but not configured correctly."""


class AIProviderError(RuntimeError):
    """Raised when the live provider fails at request time."""


@dataclass
class Attachment:
    media_type: str  # e.g. image/jpeg, application/pdf
    data_b64: str


class AIProvider(ABC):
    name: str = "base"

    @abstractmethod
    def chat(self, history: list[dict], message: str, language: str) -> str:
        """history: list of {role, content} oldest first (excluding `message`)."""

    @abstractmethod
    def explain_prescription(
        self, extracted_text: str, language: str, attachment: Optional[Attachment] = None
    ) -> str:
        ...

    @abstractmethod
    def explain_report(self, structured_summary: str, language: str) -> str:
        ...
