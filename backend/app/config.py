"""Environment-based configuration. No secrets live in source code."""
from __future__ import annotations

import os
from dataclasses import dataclass, field


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


@dataclass(frozen=True)
class Settings:
    # "demo" runs fully offline with deterministic answers.
    # "anthropic" uses Claude via the Anthropic API (needs ANTHROPIC_API_KEY).
    ai_provider: str = field(default_factory=lambda: _env("AI_PROVIDER", "demo").lower())
    anthropic_api_key: str = field(default_factory=lambda: _env("ANTHROPIC_API_KEY"))
    anthropic_model: str = field(default_factory=lambda: _env("ANTHROPIC_MODEL", "claude-opus-5-5"))
    database_path: str = field(default_factory=lambda: _env("DATABASE_PATH", "./data/bolosakhi.db"))
    cors_origins: list[str] = field(
        default_factory=lambda: [o.strip() for o in _env("CORS_ORIGINS", "*").split(",") if o.strip()]
    )
    max_upload_mb: int = field(default_factory=lambda: int(_env("MAX_UPLOAD_MB", "10") or 10))


settings = Settings()
