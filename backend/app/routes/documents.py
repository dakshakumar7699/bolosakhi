"""Prescription and investigation-report explanation workflows."""
from __future__ import annotations

import base64
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from ..config import settings
from ..models.schemas import PrescriptionResponse, ReportResponse, ReportTextRequest
from ..services import report_parser
from ..services.ai import get_provider
from ..services.ai.base import Attachment
from ..services.prescription_analyzer import analyze_prescription
from ..services.text_extraction import ALLOWED_TYPES, extract_text
from .errors import ai_errors

router = APIRouter(prefix="/api", tags=["documents"])

LANGS = {"kn", "en", "hi"}


async def _read_upload(file: UploadFile) -> bytes:
    ctype = (file.content_type or "").lower()
    if ctype not in ALLOWED_TYPES:
        raise HTTPException(415, f"Unsupported file type '{ctype}'. Upload a JPG, PNG, WEBP image, a PDF or a .txt file.")
    data = await file.read()
    if not data:
        raise HTTPException(400, "The uploaded file is empty.")
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"File is too large. Maximum size is {settings.max_upload_mb} MB.")
    return data


def _check_lang(language: str) -> str:
    if language not in LANGS:
        raise HTTPException(422, "language must be one of kn, en, hi")
    return language


@router.post("/prescription/explain", response_model=PrescriptionResponse)
async def explain_prescription(
    language: str = Form("kn"),
    text: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
) -> PrescriptionResponse:
    language = _check_lang(language)
    if not file and not (text and text.strip()):
        raise HTTPException(400, "Upload a prescription file or type its text.")
    if text and len(text) > 20000:
        raise HTTPException(413, "Text is too long (max 20,000 characters).")

    attachment = None
    extracted, method = "", "typed-text"
    if file:
        data = await _read_upload(file)
        extracted, method = extract_text(data, file.content_type.lower())
        attachment = Attachment(media_type=file.content_type.lower(), data_b64=base64.b64encode(data).decode())
    if text and text.strip():
        extracted = (extracted + "\n" + text.strip()).strip()

    analysis = analyze_prescription(extracted, language)
    provider = get_provider()
    with ai_errors():
        explanation = provider.explain_prescription(extracted, language, attachment)
    return PrescriptionResponse(
        extracted_text=extracted,
        extraction_method=method,
        findings=analysis.findings,
        unclear_lines=analysis.unclear_lines,
        explanation=explanation,
        warnings=analysis.warnings,
        provider=provider.name,
    )


def _build_report(params: list[dict], unparsed: list[str], language: str, extracted: str = "") -> ReportResponse:
    if not params:
        raise HTTPException(
            422,
            "No test values could be read. Enter one test per line like 'Hemoglobin 10.5 g/dL 12-15.5', "
            "or use the manual entry form.",
        )
    evaluated = report_parser.evaluate(params, language)
    summary = report_parser.structured_summary(evaluated, language)
    provider = get_provider()
    with ai_errors():
        explanation = provider.explain_report(summary, language)
    return ReportResponse(
        parameters=evaluated,
        unparsed_lines=unparsed,
        explanation=explanation,
        disclaimer=report_parser.REPORT_DISCLAIMER[language],
        provider=provider.name,
        extracted_text=extracted,
    )


@router.post("/report/explain", response_model=ReportResponse)
def explain_report(req: ReportTextRequest) -> ReportResponse:
    params = [p.model_dump() for p in req.parameters]
    unparsed: list[str] = []
    if req.text:
        parsed, unparsed = report_parser.parse_report_text(req.text)
        params.extend(parsed)
    for p in params:
        lo, hi = p.get("ref_low"), p.get("ref_high")
        if lo is not None and hi is not None and lo > hi:
            raise HTTPException(422, f"Reference range for '{p['name']}' is invalid (low is greater than high).")
    return _build_report(params, unparsed, req.language)


@router.post("/report/upload", response_model=ReportResponse)
async def upload_report(language: str = Form("kn"), file: UploadFile = File(...)) -> ReportResponse:
    language = _check_lang(language)
    data = await _read_upload(file)
    extracted, _method = extract_text(data, file.content_type.lower())
    if not extracted.strip():
        raise HTTPException(
            422,
            "Could not read any text from this file. Scanned or photographed reports may not be readable — "
            "please type the values instead.",
        )
    params, unparsed = report_parser.parse_report_text(extracted)
    return _build_report(params, unparsed, language, extracted)
