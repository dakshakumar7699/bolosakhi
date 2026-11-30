"""Deterministic prescription analysis: recognises known medicines,
abbreviations and dose patterns, and flags anything unclear. It explains
ONLY what is written and never fills in missing instructions."""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from .knowledge import ABBREVIATIONS, DOSE_PATTERN_TEXT, MEDICINES

_ABBR_RE = re.compile(r"\b(" + "|".join(sorted(ABBREVIATIONS, key=len, reverse=True)) + r")\b\.?", re.IGNORECASE)
_DOSE_RE = re.compile(r"(?<![\d.])([0-2½](?:\s*[-–]\s*[0-2½]){2,3})(?![\d.])")
_FORM_RE = re.compile(r"\b(tab|tablet|cap|capsule|syp|syrup|inj|injection)\b\.?", re.IGNORECASE)
_TIMING_RE = re.compile(
    r"\b(od|bd|bid|tds|tid|qid|hs|sos|prn|stat|daily|morning|night|after food|before food|"
    r"once|twice|thrice|hourly|weekly)\b|[0-2½]\s*[-–]\s*[0-2½]",
    re.IGNORECASE,
)

WARNING_TEXT = {
    "no_text": {
        "en": "No readable text could be extracted. Handwritten prescriptions are often not machine-readable. Please ask your pharmacist or doctor to read it to you.",
        "kn": "ಓದಬಹುದಾದ ಪಠ್ಯ ಸಿಗಲಿಲ್ಲ. ಕೈಬರಹದ ಚೀಟಿಗಳನ್ನು ಯಂತ್ರ ಓದಲು ಆಗದಿರಬಹುದು. ದಯವಿಟ್ಟು ಫಾರ್ಮಸಿಸ್ಟ್ ಅಥವಾ ವೈದ್ಯರಿಂದ ಓದಿಸಿಕೊಳ್ಳಿ.",
        "hi": "पढ़ने योग्य टेक्स्ट नहीं मिला। हाथ से लिखे पर्चे अक्सर मशीन से पढ़े नहीं जा सकते। कृपया फ़ार्मासिस्ट या डॉक्टर से पढ़वाएँ।",
    },
    "unknown_med": {
        "en": "Line \"{line}\" looks like a medicine, but BoloSakhi does not recognise the name. Please confirm it with your pharmacist.",
        "kn": "\"{line}\" ಸಾಲು ಔಷಧದಂತೆ ಕಾಣುತ್ತದೆ, ಆದರೆ ಹೆಸರು ಗುರುತಿಸಲಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಫಾರ್ಮಸಿಸ್ಟ್ ಬಳಿ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
        "hi": "पंक्ति \"{line}\" दवा जैसी लगती है, पर नाम पहचाना नहीं गया। कृपया फ़ार्मासिस्ट से पुष्टि करें।",
    },
    "no_timing": {
        "en": "No dose or timing is written next to {med}. BoloSakhi will not guess — ask your doctor or pharmacist how to take it.",
        "kn": "{med} ಪಕ್ಕದಲ್ಲಿ ಪ್ರಮಾಣ ಅಥವಾ ಸಮಯ ಬರೆದಿಲ್ಲ. ಬೋಲೋಸಖಿ ಊಹಿಸುವುದಿಲ್ಲ — ಹೇಗೆ ತೆಗೆದುಕೊಳ್ಳಬೇಕು ಎಂದು ವೈದ್ಯರು ಅಥವಾ ಫಾರ್ಮಸಿಸ್ಟ್ ಅವರನ್ನು ಕೇಳಿ.",
        "hi": "{med} के आगे खुराक या समय नहीं लिखा है। बोलोसखी अंदाज़ा नहीं लगाएगी — डॉक्टर या फ़ार्मासिस्ट से पूछें कि कैसे लेनी है।",
    },
    "unclear": {
        "en": "Some lines could not be read clearly. They are listed as unclear — do not rely on them.",
        "kn": "ಕೆಲವು ಸಾಲುಗಳನ್ನು ಸ್ಪಷ್ಟವಾಗಿ ಓದಲಾಗಲಿಲ್ಲ. ಅವುಗಳನ್ನು ಅಸ್ಪಷ್ಟ ಎಂದು ಗುರುತಿಸಲಾಗಿದೆ — ಅವುಗಳನ್ನು ನಂಬಬೇಡಿ.",
        "hi": "कुछ पंक्तियाँ साफ़ नहीं पढ़ी जा सकीं। उन्हें अस्पष्ट बताया गया है — उन पर भरोसा न करें।",
    },
    "follow_doctor": {
        "en": "Always follow your doctor's written instructions. Do not stop or change any medicine without asking your doctor.",
        "kn": "ಯಾವಾಗಲೂ ವೈದ್ಯರ ಲಿಖಿತ ಸೂಚನೆಗಳನ್ನು ಪಾಲಿಸಿ. ವೈದ್ಯರನ್ನು ಕೇಳದೆ ಯಾವುದೇ ಔಷಧ ನಿಲ್ಲಿಸಬೇಡಿ ಅಥವಾ ಬದಲಿಸಬೇಡಿ.",
        "hi": "हमेशा डॉक्टर के लिखे निर्देशों का पालन करें। डॉक्टर से पूछे बिना कोई दवा बंद या बदलें नहीं।",
    },
}


@dataclass
class PrescriptionAnalysis:
    findings: list[dict] = field(default_factory=list)
    unclear_lines: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    medicines_found: list[str] = field(default_factory=list)


def _is_unclear(line: str) -> bool:
    stripped = line.strip()
    if len(stripped) < 3:
        return False
    # Indic vowel signs are Unicode "Mark" characters, not alpha: count them as letters.
    letters = sum(ch.isalpha() or unicodedata.category(ch).startswith("M") for ch in stripped)
    junk = sum(
        not (ch.isalnum() or unicodedata.category(ch).startswith("M")) and ch not in " .,-–/:()%½"
        for ch in stripped
    )
    return letters / len(stripped) < 0.4 or junk / len(stripped) > 0.2


def analyze_prescription(text: str, language: str) -> PrescriptionAnalysis:
    lang = language if language in ("en", "kn", "hi") else "en"
    result = PrescriptionAnalysis()
    if not text or not text.strip():
        result.warnings.append(WARNING_TEXT["no_text"][lang])
        return result

    seen_terms: set[str] = set()
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if _is_unclear(line):
            result.unclear_lines.append(line)
            continue
        lower = line.lower()

        meds_on_line = [m for m in MEDICINES if re.search(r"\b" + re.escape(m) + r"\b", lower)]
        for med in meds_on_line:
            if med not in seen_terms:
                seen_terms.add(med)
                result.medicines_found.append(med)
                result.findings.append(
                    {"term": med.title(), "explanation": MEDICINES[med][lang], "kind": "medicine"}
                )
            if not _TIMING_RE.search(line):
                result.warnings.append(WARNING_TEXT["no_timing"][lang].format(med=med.title()))

        if not meds_on_line and _FORM_RE.search(line):
            result.warnings.append(WARNING_TEXT["unknown_med"][lang].format(line=line[:60]))

        for m in _ABBR_RE.finditer(line):
            abbr = m.group(1).upper()
            if abbr not in seen_terms:
                seen_terms.add(abbr)
                result.findings.append(
                    {"term": abbr, "explanation": ABBREVIATIONS[abbr][lang], "kind": "abbreviation"}
                )
        for m in _DOSE_RE.finditer(line):
            pattern = re.sub(r"\s+", "", m.group(1))
            if pattern not in seen_terms:
                seen_terms.add(pattern)
                result.findings.append(
                    {"term": pattern, "explanation": DOSE_PATTERN_TEXT[lang].format(p=pattern), "kind": "instruction"}
                )

    if result.unclear_lines:
        result.warnings.append(WARNING_TEXT["unclear"][lang])
    result.warnings.append(WARNING_TEXT["follow_doctor"][lang])
    return result
