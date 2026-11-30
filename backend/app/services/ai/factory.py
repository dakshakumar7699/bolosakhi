"""Chooses the AI provider from environment configuration."""
from __future__ import annotations

import logging
from functools import lru_cache

from ...config import settings
from .base import AIConfigurationError, AIProvider
from .demo_provider import DemoProvider

log = logging.getLogger(__name__)

_status: dict = {"requested": settings.ai_provider, "active": "demo", "warning": None}


@lru_cache(maxsize=1)
def get_provider() -> AIProvider:
    requested = settings.ai_provider
    if requested == "anthropic":
        try:
            from .anthropic_provider import AnthropicProvider

            provider = AnthropicProvider(settings.anthropic_api_key, settings.anthropic_model)
            _status.update(active="anthropic", warning=None, model=settings.anthropic_model)
            return provider
        except AIConfigurationError as exc:
            # The app must always start: fall back to demo mode, but say why.
            log.warning("Live AI unavailable, using demo mode: %s", exc)
            _status.update(active="demo", warning=str(exc))
            return DemoProvider()
    if requested not in ("demo", ""):
        _status["warning"] = f"Unknown AI_PROVIDER '{requested}'. Supported: demo, anthropic. Using demo."
    return DemoProvider()


def provider_status() -> dict:
    get_provider()
    return dict(_status)
