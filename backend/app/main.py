"""BoloSakhi API — FastAPI application entry point."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import settings
from .database import init_db
from .routes import chat, documents, education, languages, reminders
from .services.ai.factory import provider_status
from .services.ai.safety import DISCLAIMERS

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    logging.getLogger("bolosakhi").info("AI provider: %s", provider_status())
    yield


app = FastAPI(
    lifespan=lifespan,
    title="BoloSakhi API",
    description="Multilingual, voice-first healthcare companion — Kannada, English, Hindi.",
    version="1.0.0",
    # Served under /api so the docs work through the nginx proxy too.
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_handler(_request: Request, exc: RequestValidationError):
    # Return a readable message as well as the raw details.
    first = exc.errors()[0] if exc.errors() else {}
    field = ".".join(str(p) for p in first.get("loc", []) if p != "body")
    msg = f"{field}: {first.get('msg', 'invalid input')}" if field else first.get("msg", "invalid input")
    return JSONResponse(status_code=422, content={"detail": msg.replace("Value error, ", "")})


@app.get("/api/health")
def health():
    return {"status": "ok", "ai": provider_status(), "disclaimers": DISCLAIMERS}


for module in (chat, languages, documents, reminders, education):
    app.include_router(module.router)
