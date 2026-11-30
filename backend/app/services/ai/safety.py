"""Medical safety layer. Runs BEFORE any AI provider so emergencies are
always caught deterministically, even if the live model is unavailable."""
from __future__ import annotations

import re

# Emergency red flags in English, Kannada and Hindi (incl. common romanised forms).
EMERGENCY_PATTERNS: list[str] = [
    # English
    r"chest pain", r"chest tightness", r"heart attack", r"can'?t breathe", r"cannot breathe",
    r"difficulty breathing", r"breathless", r"short(ness)? of breath", r"unconscious",
    r"fainted", r"not waking", r"seizure", r"\bfits\b", r"having a fit", r"convulsion", r"stroke",
    r"face drooping", r"slurred speech", r"one side.*(weak|numb)", r"severe bleeding",
    r"bleeding (heavily|a lot|won'?t stop)", r"vomiting blood", r"blood in vomit",
    r"suicid", r"kill myself", r"end my life", r"overdose", r"poison", r"snake ?bite",
    r"severe burn", r"high fever.*(stiff neck|confus)", r"baby.*not (breathing|feeding)",
    r"pregnan.*bleed",
    # Kannada
    "ಎದೆ ನೋವು", "ಎದೆನೋವು", "ಉಸಿರಾಡಲು ಕಷ್ಟ", "ಉಸಿರಾಟದ ತೊಂದರೆ", "ಪ್ರಜ್ಞೆ ತಪ್ಪಿ", "ಮೂರ್ಛೆ",
    "ಸೆಳವು", "ಪಾರ್ಶ್ವವಾಯು", "ತೀವ್ರ ರಕ್ತಸ್ರಾವ", "ರಕ್ತ ವಾಂತಿ", "ಆತ್ಮಹತ್ಯೆ", "ವಿಷ ಕುಡಿ", "ವಿಷ ಸೇವ", "ಹಾವು ಕಚ್ಚ",
    # Hindi
    "सीने में दर्द", "छाती में दर्द", "सांस लेने में", "साँस लेने में", "बेहोश", "दौरा पड़",
    "मिर्गी",
    "लकवा", "बहुत खून", "खून की उल्टी", "आत्महत्या", "जहर", "ज़हर", "सांप ने काट",
    r"seene me dard", r"saans nahi", r"behosh",
]

_EMERGENCY_RE = re.compile("|".join(EMERGENCY_PATTERNS), re.IGNORECASE)

MED_CHANGE_PATTERNS = re.compile(
    r"(stop|quit|skip|double|increase|reduce|decrease|change).{0,25}(medicine|tablet|dose|insulin|medication|pill)"
    r"|(medicine|tablet|dose|insulin|medication|pill).{0,25}(stop|quit|skip|double|increase|reduce|decrease)"
    r"|ಮಾತ್ರೆ.{0,20}(ನಿಲ್ಲಿಸ|ಬಿಡ|ಹೆಚ್ಚಿಸ|ಕಡಿಮೆ)|(ನಿಲ್ಲಿಸ|ಬಿಡ).{0,20}ಮಾತ್ರೆ"
    r"|दवा.{0,20}(बंद|छोड़|बढ़ा|घटा|कम)|(बंद|छोड़).{0,20}दवा",
    re.IGNORECASE,
)

PRESCRIBE_PATTERNS = re.compile(
    r"(which|what|suggest|recommend|give me).{0,30}(medicine|tablet|antibiotic|drug)"
    r"|ಯಾವ ಮಾತ್ರೆ|ಯಾವ ಔಷಧ|कौन सी दवा|कौनसी दवा|दवा बताओ|दवा बताइए",
    re.IGNORECASE,
)

EMERGENCY_MESSAGES = {
    "en": (
        "⚠️ This may be a medical emergency. Please call 112 (or 108 for an ambulance) "
        "or go to the nearest hospital emergency department RIGHT NOW. Do not wait for "
        "symptoms to settle. If someone is with you, ask them to help you get there. "
        "BoloSakhi cannot assess emergencies."
    ),
    "kn": (
        "⚠️ ಇದು ವೈದ್ಯಕೀಯ ತುರ್ತು ಪರಿಸ್ಥಿತಿ ಆಗಿರಬಹುದು. ದಯವಿಟ್ಟು ಈಗಲೇ 112 (ಅಥವಾ ಆಂಬ್ಯುಲೆನ್ಸ್‌ಗಾಗಿ 108) "
        "ಕರೆ ಮಾಡಿ ಅಥವಾ ಹತ್ತಿರದ ಆಸ್ಪತ್ರೆಯ ತುರ್ತು ವಿಭಾಗಕ್ಕೆ ತಕ್ಷಣ ಹೋಗಿ. ಲಕ್ಷಣಗಳು ಕಡಿಮೆಯಾಗಲಿ ಎಂದು "
        "ಕಾಯಬೇಡಿ. ನಿಮ್ಮ ಜೊತೆ ಯಾರಾದರೂ ಇದ್ದರೆ ಸಹಾಯ ಕೇಳಿ. ಬೋಲೋಸಖಿ ತುರ್ತು ಸ್ಥಿತಿಯನ್ನು ಪರೀಕ್ಷಿಸಲು ಸಾಧ್ಯವಿಲ್ಲ."
    ),
    "hi": (
        "⚠️ यह एक मेडिकल इमरजेंसी हो सकती है। कृपया अभी 112 (या एम्बुलेंस के लिए 108) पर कॉल करें "
        "या तुरंत नज़दीकी अस्पताल के इमरजेंसी विभाग में जाएँ। लक्षणों के ठीक होने का इंतज़ार न करें। "
        "अगर कोई आपके साथ है तो उनसे मदद माँगें। बोलोसखी इमरजेंसी की जाँच नहीं कर सकती।"
    ),
}

MED_CHANGE_MESSAGES = {
    "en": (
        "Please do not stop, skip, or change the dose of any prescribed medicine on your own. "
        "Some medicines can cause harm if stopped suddenly. If you have side effects or concerns, "
        "speak to your doctor or pharmacist first — they can safely adjust your treatment."
    ),
    "kn": (
        "ದಯವಿಟ್ಟು ವೈದ್ಯರು ಕೊಟ್ಟ ಯಾವುದೇ ಔಷಧವನ್ನು ನೀವಾಗಿಯೇ ನಿಲ್ಲಿಸಬೇಡಿ, ಬಿಡಬೇಡಿ ಅಥವಾ ಪ್ರಮಾಣ ಬದಲಿಸಬೇಡಿ. "
        "ಕೆಲವು ಔಷಧಗಳನ್ನು ಇದ್ದಕ್ಕಿದ್ದಂತೆ ನಿಲ್ಲಿಸಿದರೆ ಹಾನಿಯಾಗಬಹುದು. ಅಡ್ಡಪರಿಣಾಮ ಅಥವಾ ಸಂದೇಹವಿದ್ದರೆ ಮೊದಲು "
        "ನಿಮ್ಮ ವೈದ್ಯರು ಅಥವಾ ಫಾರ್ಮಸಿಸ್ಟ್ ಜೊತೆ ಮಾತನಾಡಿ."
    ),
    "hi": (
        "कृपया डॉक्टर की लिखी किसी भी दवा को अपने आप बंद न करें, न छोड़ें और न ही उसकी खुराक बदलें। "
        "कुछ दवाएँ अचानक बंद करने से नुकसान हो सकता है। साइड इफ़ेक्ट या चिंता हो तो पहले अपने डॉक्टर "
        "या फ़ार्मासिस्ट से बात करें।"
    ),
}

NO_PRESCRIBE_MESSAGES = {
    "en": (
        "I can't recommend or prescribe medicines — only a qualified doctor who examines you can do that safely. "
        "I can explain what a medicine your doctor has given you is generally used for, or help you prepare "
        "questions for your doctor."
    ),
    "kn": (
        "ನಾನು ಔಷಧಗಳನ್ನು ಸೂಚಿಸಲು ಅಥವಾ ಬರೆದುಕೊಡಲು ಸಾಧ್ಯವಿಲ್ಲ — ನಿಮ್ಮನ್ನು ಪರೀಕ್ಷಿಸುವ ಅರ್ಹ ವೈದ್ಯರು ಮಾತ್ರ ಅದನ್ನು "
        "ಸುರಕ್ಷಿತವಾಗಿ ಮಾಡಬಹುದು. ನಿಮ್ಮ ವೈದ್ಯರು ಕೊಟ್ಟ ಔಷಧ ಸಾಮಾನ್ಯವಾಗಿ ಯಾವುದಕ್ಕೆ ಬಳಸುತ್ತಾರೆ ಎಂದು ವಿವರಿಸಲು "
        "ಅಥವಾ ವೈದ್ಯರನ್ನು ಕೇಳಬೇಕಾದ ಪ್ರಶ್ನೆಗಳನ್ನು ಸಿದ್ಧಪಡಿಸಲು ನಾನು ಸಹಾಯ ಮಾಡಬಲ್ಲೆ."
    ),
    "hi": (
        "मैं दवाएँ सुझा या लिख नहीं सकती — यह केवल एक योग्य डॉक्टर ही आपकी जाँच करके सुरक्षित रूप से कर सकते हैं। "
        "आपके डॉक्टर की दी हुई दवा आम तौर पर किस लिए होती है, यह मैं समझा सकती हूँ, या डॉक्टर से पूछने के लिए "
        "सवाल तैयार करने में मदद कर सकती हूँ।"
    ),
}

DISCLAIMERS = {
    "en": "BoloSakhi gives general health education only. It does not replace a doctor.",
    "kn": "ಬೋಲೋಸಖಿ ಸಾಮಾನ್ಯ ಆರೋಗ್ಯ ಮಾಹಿತಿ ಮಾತ್ರ ನೀಡುತ್ತದೆ. ಇದು ವೈದ್ಯರ ಬದಲಿ ಅಲ್ಲ.",
    "hi": "बोलोसखी केवल सामान्य स्वास्थ्य जानकारी देती है। यह डॉक्टर की जगह नहीं ले सकती।",
}


def is_emergency(text: str) -> bool:
    return bool(_EMERGENCY_RE.search(text or ""))


def asks_medication_change(text: str) -> bool:
    return bool(MED_CHANGE_PATTERNS.search(text or ""))


def asks_for_prescription(text: str) -> bool:
    return bool(PRESCRIBE_PATTERNS.search(text or ""))
