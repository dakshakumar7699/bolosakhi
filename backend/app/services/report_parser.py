"""Parse free-text lab reports into structured parameters and compare each
value ONLY against the reference range supplied on the report itself."""
from __future__ import annotations

import re
from typing import Optional

from .knowledge import GENERIC_PARAM_TEXT, lookup_lab

_NUM = r"\d+(?:\.\d+)?"
_STANDALONE_NUM = re.compile(r"(?<![A-Za-z0-9.])(" + _NUM + r")(?![A-Za-z0-9])")
_RANGE = re.compile(r"(" + _NUM + r")\s*(?:-|–|to)\s*(" + _NUM + r")")
_UPPER = re.compile(r"(?:<|≤|upto|up to|less than|below)\s*(" + _NUM + r")", re.IGNORECASE)
_LOWER = re.compile(r"(?:>|≥|more than|above)\s*(" + _NUM + r")", re.IGNORECASE)
_THOUSANDS = re.compile(r"(?<=\d),(?=\d)")
# Header lines on reports that contain numbers but are not test results.
_NOT_A_TEST = re.compile(
    r"\b(date|age|patient|name|id|uhid|phone|mobile|sample|collected|reported|page|lab no|ref\.? by|dr\.?)\b",
    re.IGNORECASE,
)


def _status(value: float, lo: Optional[float], hi: Optional[float]) -> str:
    if lo is None and hi is None:
        return "no_range"
    if lo is not None and value < lo:
        return "low"
    if hi is not None and value > hi:
        return "high"
    return "normal"


def parse_line(line: str) -> Optional[dict]:
    clean = _THOUSANDS.sub("", line.strip())
    if not clean:
        return None
    value_match = None
    for m in _STANDALONE_NUM.finditer(clean):
        if re.search(r"[A-Za-z]", clean[: m.start()]):
            value_match = m
            break
    if not value_match:
        return None
    name = clean[: value_match.start()].strip(" :-\t=")
    if len(name) < 2 or len(name) > 80 or _NOT_A_TEST.search(name):
        return None
    value = float(value_match.group(1))
    rest = clean[value_match.end():]

    lo = hi = None
    range_start = len(rest)
    if m := _RANGE.search(rest):
        lo, hi = float(m.group(1)), float(m.group(2))
        range_start = m.start()
    elif m := _UPPER.search(rest):
        hi = float(m.group(1))
        range_start = m.start()
    elif m := _LOWER.search(rest):
        lo = float(m.group(1))
        range_start = m.start()
    unit = rest[:range_start].strip(" :()[]\t")
    unit = re.sub(r"(?i)\b(ref(erence)?|range|normal|interval|bio\.?)\b.*$", "", unit).strip(" :()[]")[:30]
    return {"name": name, "value": value, "unit": unit, "ref_low": lo, "ref_high": hi}


def parse_report_text(text: str) -> tuple[list[dict], list[str]]:
    params, unparsed = [], []
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        parsed = parse_line(line)
        if parsed:
            params.append(parsed)
        elif re.search(r"\d", line) and re.search(r"[A-Za-z]", line):
            unparsed.append(line)
    return params, unparsed


def evaluate(params: list[dict], language: str) -> list[dict]:
    lang = language if language in ("en", "kn", "hi") else "en"
    out = []
    for p in params:
        _, info = lookup_lab(p["name"])
        about = info[lang] if info else GENERIC_PARAM_TEXT[lang]
        out.append({**p, "status": _status(p["value"], p.get("ref_low"), p.get("ref_high")), "about": about})
    return out


STATUS_WORDS = {
    "en": {"low": "LOW", "high": "HIGH", "normal": "within range", "no_range": "no reference range given"},
    "kn": {"low": "ಕಡಿಮೆ", "high": "ಹೆಚ್ಚು", "normal": "ಸಾಮಾನ್ಯ ಮಿತಿಯಲ್ಲಿದೆ", "no_range": "ಉಲ್ಲೇಖ ಮಿತಿ ನೀಡಿಲ್ಲ"},
    "hi": {"low": "कम", "high": "ज़्यादा", "normal": "सीमा के भीतर", "no_range": "संदर्भ सीमा नहीं दी गई"},
}

REPORT_DISCLAIMER = {
    "en": "Educational explanation only. Only your doctor can interpret these results together with your symptoms, history and examination.",
    "kn": "ಇದು ಶೈಕ್ಷಣಿಕ ವಿವರಣೆ ಮಾತ್ರ. ನಿಮ್ಮ ಲಕ್ಷಣಗಳು, ಇತಿಹಾಸ ಮತ್ತು ಪರೀಕ್ಷೆಯೊಂದಿಗೆ ಈ ಫಲಿತಾಂಶಗಳನ್ನು ನಿಮ್ಮ ವೈದ್ಯರು ಮಾತ್ರ ಅರ್ಥೈಸಬಲ್ಲರು.",
    "hi": "यह केवल शैक्षिक जानकारी है। इन नतीजों को आपके लक्षणों, इतिहास और जाँच के साथ केवल आपके डॉक्टर ही समझ सकते हैं।",
}


def structured_summary(evaluated: list[dict], language: str) -> str:
    words = STATUS_WORDS.get(language, STATUS_WORDS["en"])
    lines = []
    for p in evaluated:
        rng = ""
        if p["ref_low"] is not None or p["ref_high"] is not None:
            rng = f" (ref {p['ref_low'] if p['ref_low'] is not None else ''}–{p['ref_high'] if p['ref_high'] is not None else ''})"
        lines.append(f"- {p['name']}: {p['value']:g} {p['unit']}{rng} → {words[p['status']]}")
    return "\n".join(lines)
