"""Maps AI-layer exceptions to clear HTTP errors."""
from __future__ import annotations

from contextlib import contextmanager

from fastapi import HTTPException

from ..services.ai.base import AIConfigurationError, AIProviderError


@contextmanager
def ai_errors():
    try:
        yield
    except AIConfigurationError as exc:
        raise HTTPException(status_code=503, detail=f"Live AI is not configured correctly: {exc}") from exc
    except AIProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
