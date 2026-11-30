from __future__ import annotations

from fastapi import APIRouter

from ..models.schemas import Language

router = APIRouter(prefix="/api", tags=["languages"])

LANGUAGES = [
    Language(code="kn", name="Kannada", native_name="ಕನ್ನಡ", speech_code="kn-IN", greeting="ನಮಸ್ಕಾರ"),
    Language(code="en", name="English", native_name="English", speech_code="en-IN", greeting="Hello"),
    Language(code="hi", name="Hindi", native_name="हिन्दी", speech_code="hi-IN", greeting="नमस्ते"),
]


@router.get("/languages", response_model=list[Language])
def list_languages() -> list[Language]:
    return LANGUAGES
