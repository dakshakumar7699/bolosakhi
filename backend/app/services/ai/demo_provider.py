"""Deterministic offline provider. Same input -> same output, no network,
no API key. Built from the curated knowledge base so it never invents facts."""
from __future__ import annotations

import re
from typing import Optional

from ..education_data import NAVIGATION, TOPICS, find_topic
from ..prescription_analyzer import analyze_prescription
from .base import AIProvider, Attachment

T = {
    "greeting": {
        "en": "Namaskara! I am BoloSakhi, your health companion. You can ask me about fever, diabetes, blood pressure, dengue, anaemia or emergency warning signs. I can also explain your prescription or lab report — use the cards on the home screen.",
        "kn": "ನಮಸ್ಕಾರ! ನಾನು ಬೋಲೋಸಖಿ, ನಿಮ್ಮ ಆರೋಗ್ಯ ಸಂಗಾತಿ. ಜ್ವರ, ಮಧುಮೇಹ, ರಕ್ತದೊತ್ತಡ, ಡೆಂಗ್ಯೂ, ರಕ್ತಹೀನತೆ ಅಥವಾ ತುರ್ತು ಲಕ್ಷಣಗಳ ಬಗ್ಗೆ ಕೇಳಬಹುದು. ನಿಮ್ಮ ಔಷಧ ಚೀಟಿ ಅಥವಾ ಪರೀಕ್ಷಾ ವರದಿಯನ್ನೂ ವಿವರಿಸಬಲ್ಲೆ — ಮುಖಪುಟದ ಕಾರ್ಡ್‌ಗಳನ್ನು ಬಳಸಿ.",
        "hi": "नमस्ते! मैं बोलोसखी हूँ, आपकी स्वास्थ्य साथी। आप बुखार, डायबिटीज़, ब्लड प्रेशर, डेंगू, खून की कमी या इमरजेंसी संकेतों के बारे में पूछ सकते हैं। मैं आपका पर्चा या लैब रिपोर्ट भी समझा सकती हूँ — होम स्क्रीन के कार्ड इस्तेमाल करें।",
    },
    "fallback": {
        "en": "I'm running in offline demo mode, so I can only answer about a few topics: fever, diabetes, blood pressure, dengue, anaemia, emergency signs, preparing for a doctor visit, and questions to ask your doctor. I don't want to guess about anything else. For other concerns, please speak to a doctor or call the free health helpline 104.",
        "kn": "ನಾನು ಆಫ್‌ಲೈನ್ ಡೆಮೊ ಮೋಡ್‌ನಲ್ಲಿದ್ದೇನೆ, ಹಾಗಾಗಿ ಕೆಲವು ವಿಷಯಗಳ ಬಗ್ಗೆ ಮಾತ್ರ ಉತ್ತರಿಸಬಲ್ಲೆ: ಜ್ವರ, ಮಧುಮೇಹ, ರಕ್ತದೊತ್ತಡ, ಡೆಂಗ್ಯೂ, ರಕ್ತಹೀನತೆ, ತುರ್ತು ಲಕ್ಷಣಗಳು, ವೈದ್ಯರ ಭೇಟಿಗೆ ತಯಾರಿ ಮತ್ತು ವೈದ್ಯರನ್ನು ಕೇಳಬೇಕಾದ ಪ್ರಶ್ನೆಗಳು. ಬೇರೆ ವಿಷಯಗಳ ಬಗ್ಗೆ ನಾನು ಊಹಿಸುವುದಿಲ್ಲ. ದಯವಿಟ್ಟು ವೈದ್ಯರನ್ನು ಸಂಪರ್ಕಿಸಿ ಅಥವಾ ಉಚಿತ ಆರೋಗ್ಯ ಸಹಾಯವಾಣಿ 104 ಕರೆ ಮಾಡಿ.",
        "hi": "मैं ऑफ़लाइन डेमो मोड में हूँ, इसलिए कुछ ही विषयों पर जवाब दे सकती हूँ: बुखार, डायबिटीज़, ब्लड प्रेशर, डेंगू, खून की कमी, इमरजेंसी संकेत, डॉक्टर के पास जाने की तैयारी और डॉक्टर से पूछने वाले सवाल। बाकी पर मैं अंदाज़ा नहीं लगाऊँगी। कृपया डॉक्टर से बात करें या मुफ़्त स्वास्थ्य हेल्पलाइन 104 पर कॉल करें।",
    },
    "warning_label": {"en": "Warning signs — see a doctor urgently if you notice:", "kn": "ಎಚ್ಚರಿಕೆಯ ಲಕ್ಷಣಗಳು — ಇವು ಕಂಡರೆ ತಕ್ಷಣ ವೈದ್ಯರನ್ನು ಕಾಣಿ:", "hi": "चेतावनी संकेत — ये दिखें तो तुरंत डॉक्टर को दिखाएँ:"},
    "prevention_label": {"en": "Prevention:", "kn": "ತಡೆಗಟ್ಟುವಿಕೆ:", "hi": "बचाव:"},
    "prep_label": {"en": "Before your doctor visit:", "kn": "ವೈದ್ಯರ ಭೇಟಿಗೆ ಮೊದಲು:", "hi": "डॉक्टर के पास जाने से पहले:"},
    "questions_label": {"en": "Good questions to ask your doctor:", "kn": "ವೈದ್ಯರನ್ನು ಕೇಳಬಹುದಾದ ಪ್ರಶ್ನೆಗಳು:", "hi": "डॉक्टर से पूछने के लिए अच्छे सवाल:"},
    "use_rx_card": {
        "en": "To understand a prescription, tap 'Understand my prescription' on the home screen and upload a photo or PDF. I will explain only what is written and flag anything unclear.",
        "kn": "ಔಷಧ ಚೀಟಿ ಅರ್ಥ ಮಾಡಿಕೊಳ್ಳಲು ಮುಖಪುಟದಲ್ಲಿ 'ನನ್ನ ಔಷಧ ಚೀಟಿ ಅರ್ಥಮಾಡಿಕೊಳ್ಳಿ' ಒತ್ತಿ ಫೋಟೋ ಅಥವಾ PDF ಅಪ್‌ಲೋಡ್ ಮಾಡಿ. ಬರೆದದ್ದನ್ನು ಮಾತ್ರ ವಿವರಿಸುತ್ತೇನೆ, ಅಸ್ಪಷ್ಟವಾದದ್ದನ್ನು ಗುರುತಿಸುತ್ತೇನೆ.",
        "hi": "पर्चा समझने के लिए होम स्क्रीन पर 'मेरा पर्चा समझें' दबाएँ और फ़ोटो या PDF अपलोड करें। मैं सिर्फ़ लिखी बातें समझाऊँगी और अस्पष्ट चीज़ें बताऊँगी।",
    },
    "use_report_card": {
        "en": "To understand a lab report, tap 'Understand my report' on the home screen. You can upload it or type the values with their reference ranges.",
        "kn": "ಪರೀಕ್ಷಾ ವರದಿ ಅರ್ಥ ಮಾಡಿಕೊಳ್ಳಲು ಮುಖಪುಟದಲ್ಲಿ 'ನನ್ನ ವರದಿ ಅರ್ಥಮಾಡಿಕೊಳ್ಳಿ' ಒತ್ತಿ. ಅಪ್‌ಲೋಡ್ ಮಾಡಬಹುದು ಅಥವಾ ಮೌಲ್ಯಗಳನ್ನು ಉಲ್ಲೇಖ ಮಿತಿಯೊಂದಿಗೆ ಟೈಪ್ ಮಾಡಬಹುದು.",
        "hi": "लैब रिपोर्ट समझने के लिए होम स्क्रीन पर 'मेरी रिपोर्ट समझें' दबाएँ। आप उसे अपलोड कर सकते हैं या मान और संदर्भ सीमा टाइप कर सकते हैं।",
    },
    "rx_intro": {"en": "Here is what I could read from your prescription:", "kn": "ನಿಮ್ಮ ಔಷಧ ಚೀಟಿಯಿಂದ ನಾನು ಓದಲು ಸಾಧ್ಯವಾದದ್ದು:", "hi": "आपके पर्चे से मैं जो पढ़ सकी:"},
    "rx_none": {
        "en": "I could not recognise any medicine names or instructions. Please ask your pharmacist or doctor to explain it.",
        "kn": "ಯಾವುದೇ ಔಷಧದ ಹೆಸರು ಅಥವಾ ಸೂಚನೆ ಗುರುತಿಸಲಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಫಾರ್ಮಸಿಸ್ಟ್ ಅಥವಾ ವೈದ್ಯರಿಂದ ವಿವರಿಸಿಕೊಳ್ಳಿ.",
        "hi": "कोई दवा का नाम या निर्देश पहचाना नहीं गया। कृपया फ़ार्मासिस्ट या डॉक्टर से समझें।",
    },
    "report_intro": {"en": "Summary of your report (compared with the ranges printed on it):", "kn": "ನಿಮ್ಮ ವರದಿಯ ಸಾರಾಂಶ (ಅದರಲ್ಲಿ ಮುದ್ರಿಸಿದ ಮಿತಿಗಳೊಂದಿಗೆ ಹೋಲಿಸಲಾಗಿದೆ):", "hi": "आपकी रिपोर्ट का सार (उस पर छपी सीमाओं से तुलना):"},
    "report_all_normal": {"en": "All values with a reference range are within that range.", "kn": "ಮಿತಿ ನೀಡಿರುವ ಎಲ್ಲಾ ಮೌಲ್ಯಗಳು ಆ ಮಿತಿಯೊಳಗಿವೆ.", "hi": "जिन मानों की सीमा दी गई है, वे सभी सीमा के भीतर हैं।"},
    "report_next": {
        "en": "Please show this report to your doctor. Only they can tell what it means for you.",
        "kn": "ದಯವಿಟ್ಟು ಈ ವರದಿಯನ್ನು ನಿಮ್ಮ ವೈದ್ಯರಿಗೆ ತೋರಿಸಿ. ನಿಮಗೆ ಇದರ ಅರ್ಥವೇನು ಎಂದು ಅವರು ಮಾತ್ರ ಹೇಳಬಲ್ಲರು.",
        "hi": "कृपया यह रिपोर्ट अपने डॉक्टर को दिखाएँ। आपके लिए इसका क्या मतलब है, यह वही बता सकते हैं।",
    },
}

_GREETING = re.compile(r"^\s*(hi|hello|hey|namaskara|namaste|namaskar|ನಮಸ್ಕಾರ|ನಮಸ್ತೆ|नमस्ते|नमस्कार)\b", re.IGNORECASE)
_PREP = re.compile(r"appointment|prepare|visit|ತಯಾರಿ|ಭೇಟಿ|अपॉइंटमेंट|तैयारी", re.IGNORECASE)
_QUESTIONS = re.compile(r"question|ask (the |my )?doctor|ಪ್ರಶ್ನೆ|सवाल|प्रश्न", re.IGNORECASE)
_RX = re.compile(r"prescription|ಚೀಟಿ|पर्चा|पर्ची", re.IGNORECASE)
_REPORT = re.compile(r"report|lab|test result|ವರದಿ|रिपोर्ट", re.IGNORECASE)


def _lang(language: str) -> str:
    return language if language in ("en", "kn", "hi") else "en"


def _bullets(items: list[str]) -> str:
    return "\n".join(f"• {i}" for i in items)


class DemoProvider(AIProvider):
    name = "demo"

    def chat(self, history: list[dict], message: str, language: str) -> str:
        lang = _lang(language)
        topic = find_topic(message)
        if topic:
            c = topic[lang]
            return (
                f"{c['title']}: {c['summary']}\n\n"
                f"{T['warning_label'][lang]}\n{_bullets(c['warning_signs'])}\n\n"
                f"{T['prevention_label'][lang]}\n{_bullets(c['prevention'])}\n\n"
                f"{c['when_to_seek_care']}"
            )
        if _QUESTIONS.search(message):
            return f"{T['questions_label'][lang]}\n{_bullets(NAVIGATION['doctor_questions'][lang])}"
        if _PREP.search(message):
            return f"{T['prep_label'][lang]}\n{_bullets(NAVIGATION['appointment_prep'][lang])}"
        if _RX.search(message):
            return T["use_rx_card"][lang]
        if _REPORT.search(message):
            return T["use_report_card"][lang]
        if _GREETING.search(message):
            return T["greeting"][lang]
        return T["fallback"][lang]

    def explain_prescription(
        self, extracted_text: str, language: str, attachment: Optional[Attachment] = None
    ) -> str:
        lang = _lang(language)
        analysis = analyze_prescription(extracted_text, lang)
        if not analysis.findings:
            return T["rx_none"][lang]
        lines = [T["rx_intro"][lang]]
        for f in analysis.findings:
            lines.append(f"• {f['term']}: {f['explanation']}")
        return "\n".join(lines)

    def explain_report(self, structured_summary: str, language: str) -> str:
        lang = _lang(language)
        out = [T["report_intro"][lang], structured_summary]
        if not any(w in structured_summary for w in ("LOW", "HIGH", "ಕಡಿಮೆ", "ಹೆಚ್ಚು", "कम", "ज़्यादा")):
            out.append(T["report_all_normal"][lang])
        out.append(T["report_next"][lang])
        return "\n\n".join(out)


# Exposed for tests / topic listing
TOPIC_IDS = [t["id"] for t in TOPICS]
