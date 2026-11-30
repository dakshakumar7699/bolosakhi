"""Small in-memory, per-client-IP rate limiter for the AI-backed endpoints.

Protects a live API key from being drained by a public deployment. It is
per-process, which matches the single-process deployment (one uvicorn
worker on Render / in Docker). Set RATE_LIMIT_PER_MINUTE=0 to disable.
"""
from __future__ import annotations

import threading
import time
from collections import deque

from fastapi import HTTPException, Request

from ..config import settings


class RateLimiter:
    def __init__(self, limit: int, window_seconds: float = 60.0, max_keys: int = 10_000):
        self.limit = limit
        self.window = window_seconds
        self.max_keys = max_keys
        self._hits: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def hit(self, key: str) -> float:
        """Records a request. Returns 0 if allowed, else seconds until a slot frees up."""
        if self.limit <= 0:
            return 0.0
        now = time.monotonic()
        with self._lock:
            if len(self._hits) > self.max_keys:  # bound memory under many distinct IPs
                self._hits.clear()
            q = self._hits.setdefault(key, deque())
            while q and now - q[0] >= self.window:
                q.popleft()
            if len(q) >= self.limit:
                return max(1.0, self.window - (now - q[0]))
            q.append(now)
            return 0.0


limiter = RateLimiter(settings.rate_limit_per_minute)


def rate_limited(request: Request) -> None:
    """FastAPI dependency. Client IP comes from the proxy's X-Forwarded-For
    (uvicorn runs with --proxy-headers --forwarded-allow-ips='*')."""
    key = request.client.host if request.client else "unknown"
    wait = limiter.hit(key)
    if wait:
        raise HTTPException(
            status_code=429,
            detail=f"Too many requests. Please wait {int(wait)} seconds and try again.",
            headers={"Retry-After": str(int(wait))},
        )
