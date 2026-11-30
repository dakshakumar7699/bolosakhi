"""Curated, conservative reference data used by the deterministic demo mode
and by the report/prescription analysers. Kept deliberately general: what a
medicine or test is commonly used for — never doses or personal advice."""
from __future__ import annotations

# --- Medicines: common generic names -> general purpose -------------------
MEDICINES: dict[str, dict[str, str]] = {
    "paracetamol": {
        "en": "Commonly used to reduce fever and relieve mild to moderate pain.",
        "kn": "ಸಾಮಾನ್ಯವಾಗಿ ಜ್ವರ ಕಡಿಮೆ ಮಾಡಲು ಮತ್ತು ಸಣ್ಣ ನೋವು ನಿವಾರಣೆಗೆ ಬಳಸುತ್ತಾರೆ.",
        "hi": "आम तौर पर बुखार कम करने और हल्के दर्द से राहत के लिए दी जाती है।",
    },
    "metformin": {
        "en": "Commonly used to control blood sugar in type 2 diabetes.",
        "kn": "ಸಾಮಾನ್ಯವಾಗಿ ಟೈಪ್ 2 ಮಧುಮೇಹದಲ್ಲಿ ರಕ್ತದ ಸಕ್ಕರೆ ನಿಯಂತ್ರಿಸಲು ಬಳಸುತ್ತಾರೆ.",
        "hi": "आम तौर पर टाइप 2 डायबिटीज़ में ब्लड शुगर नियंत्रित करने के लिए दी जाती है।",
    },
    "amlodipine": {
        "en": "Commonly used to lower high blood pressure.",
        "kn": "ಸಾಮಾನ್ಯವಾಗಿ ಅಧಿಕ ರಕ್ತದೊತ್ತಡ ಕಡಿಮೆ ಮಾಡಲು ಬಳಸುತ್ತಾರೆ.",
        "hi": "आम तौर पर हाई ब्लड प्रेशर कम करने के लिए दी जाती है।",
    },
    "telmisartan": {
        "en": "Commonly used to lower high blood pressure.",
        "kn": "ಸಾಮಾನ್ಯವಾಗಿ ಅಧಿಕ ರಕ್ತದೊತ್ತಡ ಕಡಿಮೆ ಮಾಡಲು ಬಳಸುತ್ತಾರೆ.",
        "hi": "आम तौर पर हाई ब्लड प्रेशर कम करने के लिए दी जाती है।",
    },
    "atorvastatin": {
        "en": "Commonly used to lower cholesterol and reduce heart-disease risk.",
        "kn": "ಸಾಮಾನ್ಯವಾಗಿ ಕೊಲೆಸ್ಟ್ರಾಲ್ ಕಡಿಮೆ ಮಾಡಲು ಮತ್ತು ಹೃದಯ ರೋಗದ ಅಪಾಯ ತಗ್ಗಿಸಲು ಬಳಸುತ್ತಾರೆ.",
        "hi": "आम तौर पर कोलेस्ट्रॉल कम करने और दिल की बीमारी का खतरा घटाने के लिए दी जाती है।",
    },
    "amoxicillin": {
        "en": "An antibiotic commonly used for certain bacterial infections. Antibiotics are usually taken for the full course your doctor wrote.",
        "kn": "ಕೆಲವು ಬ್ಯಾಕ್ಟೀರಿಯಾ ಸೋಂಕುಗಳಿಗೆ ಬಳಸುವ ಆ್ಯಂಟಿಬಯಾಟಿಕ್. ವೈದ್ಯರು ಬರೆದಷ್ಟು ದಿನ ಪೂರ್ತಿ ತೆಗೆದುಕೊಳ್ಳುವುದು ಸಾಮಾನ್ಯ.",
        "hi": "कुछ बैक्टीरियल संक्रमणों में दी जाने वाली एंटीबायोटिक। आम तौर पर डॉक्टर के लिखे पूरे दिनों तक ली जाती है।",
    },
    "azithromycin": {
        "en": "An antibiotic commonly used for certain bacterial infections.",
        "kn": "ಕೆಲವು ಬ್ಯಾಕ್ಟೀರಿಯಾ ಸೋಂಕುಗಳಿಗೆ ಬಳಸುವ ಆ್ಯಂಟಿಬಯಾಟಿಕ್.",
        "hi": "कुछ बैक्टीरियल संक्रमणों में दी जाने वाली एंटीबायोटिक।",
    },
    "pantoprazole": {
        "en": "Commonly used to reduce stomach acid (acidity, ulcers, reflux).",
        "kn": "ಸಾಮಾನ್ಯವಾಗಿ ಹೊಟ್ಟೆಯ ಆಮ್ಲ (ಅಸಿಡಿಟಿ, ಹುಣ್ಣು) ಕಡಿಮೆ ಮಾಡಲು ಬಳಸುತ್ತಾರೆ.",
        "hi": "आम तौर पर पेट का एसिड (एसिडिटी, अल्सर) कम करने के लिए दी जाती है।",
    },
    "omeprazole": {
        "en": "Commonly used to reduce stomach acid.",
        "kn": "ಸಾಮಾನ್ಯವಾಗಿ ಹೊಟ್ಟೆಯ ಆಮ್ಲ ಕಡಿಮೆ ಮಾಡಲು ಬಳಸುತ್ತಾರೆ.",
        "hi": "आम तौर पर पेट का एसिड कम करने के लिए दी जाती है।",
    },
    "cetirizine": {
        "en": "An anti-allergy medicine commonly used for sneezing, runny nose and itching. It can cause sleepiness.",
        "kn": "ಸೀನು, ಮೂಗು ಸೋರುವುದು, ತುರಿಕೆಗೆ ಬಳಸುವ ಅಲರ್ಜಿ ನಿರೋಧಕ ಔಷಧ. ನಿದ್ದೆ ಬರಿಸಬಹುದು.",
        "hi": "छींक, नाक बहना और खुजली में दी जाने वाली एलर्जी की दवा। इससे नींद आ सकती है।",
    },
    "ibuprofen": {
        "en": "A pain and inflammation reliever. Usually taken after food.",
        "kn": "ನೋವು ಮತ್ತು ಊತ ಕಡಿಮೆ ಮಾಡುವ ಔಷಧ. ಸಾಮಾನ್ಯವಾಗಿ ಊಟದ ನಂತರ ತೆಗೆದುಕೊಳ್ಳುತ್ತಾರೆ.",
        "hi": "दर्द और सूजन कम करने की दवा। आम तौर पर खाने के बाद ली जाती है।",
    },
    "levothyroxine": {
        "en": "Thyroid hormone replacement, commonly for an underactive thyroid. Often taken on an empty stomach.",
        "kn": "ಥೈರಾಯ್ಡ್ ಕಡಿಮೆ ಇದ್ದಾಗ ಬಳಸುವ ಥೈರಾಯ್ಡ್ ಹಾರ್ಮೋನ್. ಹೆಚ್ಚಾಗಿ ಖಾಲಿ ಹೊಟ್ಟೆಯಲ್ಲಿ ತೆಗೆದುಕೊಳ್ಳುತ್ತಾರೆ.",
        "hi": "थायरॉइड कम होने पर दिया जाने वाला हार्मोन। अक्सर खाली पेट लिया जाता है।",
    },
    "insulin": {
        "en": "A hormone injection used to control blood sugar in diabetes.",
        "kn": "ಮಧುಮೇಹದಲ್ಲಿ ರಕ್ತದ ಸಕ್ಕರೆ ನಿಯಂತ್ರಿಸಲು ನೀಡುವ ಹಾರ್ಮೋನ್ ಇಂಜೆಕ್ಷನ್.",
        "hi": "डायबिटीज़ में ब्लड शुगर नियंत्रित करने का हार्मोन इंजेक्शन।",
    },
    "aspirin": {
        "en": "Used in low doses to help prevent blood clots in some heart conditions, and in other doses for pain.",
        "kn": "ಕೆಲವು ಹೃದಯ ಸಮಸ್ಯೆಗಳಲ್ಲಿ ರಕ್ತ ಹೆಪ್ಪುಗಟ್ಟುವುದನ್ನು ತಡೆಯಲು ಬಳಸುತ್ತಾರೆ.",
        "hi": "कुछ दिल की बीमारियों में खून के थक्के रोकने के लिए दी जाती है।",
    },
    "ors": {
        "en": "Oral rehydration salts — replace water and salts lost in diarrhoea or vomiting.",
        "kn": "ಭೇದಿ ಅಥವಾ ವಾಂತಿಯಲ್ಲಿ ಕಳೆದುಕೊಂಡ ನೀರು ಮತ್ತು ಲವಣ ಮರುಪೂರಣ ಮಾಡುವ ದ್ರಾವಣ.",
        "hi": "दस्त या उल्टी में खोया पानी और नमक वापस देने वाला घोल।",
    },
    "folic acid": {
        "en": "A B-vitamin, commonly given in pregnancy and for some types of anaemia.",
        "kn": "ಬಿ-ವಿಟಮಿನ್; ಗರ್ಭಾವಸ್ಥೆಯಲ್ಲಿ ಮತ್ತು ಕೆಲವು ರಕ್ತಹೀನತೆಯಲ್ಲಿ ನೀಡುತ್ತಾರೆ.",
        "hi": "एक बी-विटामिन; गर्भावस्था और कुछ तरह के एनीमिया में दिया जाता है।",
    },
    "ferrous": {
        "en": "Iron supplement, commonly for iron-deficiency anaemia. May darken stools.",
        "kn": "ಕಬ್ಬಿಣದ ಪೂರಕ; ರಕ್ತಹೀನತೆಗೆ ನೀಡುತ್ತಾರೆ. ಮಲ ಕಪ್ಪಾಗಬಹುದು.",
        "hi": "आयरन सप्लीमेंट; खून की कमी में दिया जाता है। मल काला हो सकता है।",
    },
}

# --- Prescription abbreviations ------------------------------------------
ABBREVIATIONS: dict[str, dict[str, str]] = {
    "OD": {"en": "once a day", "kn": "ದಿನಕ್ಕೆ ಒಂದು ಬಾರಿ", "hi": "दिन में एक बार"},
    "BD": {"en": "twice a day", "kn": "ದಿನಕ್ಕೆ ಎರಡು ಬಾರಿ", "hi": "दिन में दो बार"},
    "BID": {"en": "twice a day", "kn": "ದಿನಕ್ಕೆ ಎರಡು ಬಾರಿ", "hi": "दिन में दो बार"},
    "TDS": {"en": "three times a day", "kn": "ದಿನಕ್ಕೆ ಮೂರು ಬಾರಿ", "hi": "दिन में तीन बार"},
    "TID": {"en": "three times a day", "kn": "ದಿನಕ್ಕೆ ಮೂರು ಬಾರಿ", "hi": "दिन में तीन बार"},
    "QID": {"en": "four times a day", "kn": "ದಿನಕ್ಕೆ ನಾಲ್ಕು ಬಾರಿ", "hi": "दिन में चार बार"},
    "HS": {"en": "at bedtime", "kn": "ಮಲಗುವ ಮುನ್ನ", "hi": "सोने से पहले"},
    "SOS": {"en": "only if needed", "kn": "ಅಗತ್ಯವಿದ್ದಾಗ ಮಾತ್ರ", "hi": "ज़रूरत पड़ने पर ही"},
    "PRN": {"en": "only if needed", "kn": "ಅಗತ್ಯವಿದ್ದಾಗ ಮಾತ್ರ", "hi": "ज़रूरत पड़ने पर ही"},
    "AC": {"en": "before food", "kn": "ಊಟದ ಮೊದಲು", "hi": "खाने से पहले"},
    "PC": {"en": "after food", "kn": "ಊಟದ ನಂತರ", "hi": "खाने के बाद"},
    "STAT": {"en": "immediately, once", "kn": "ತಕ್ಷಣ, ಒಮ್ಮೆ", "hi": "तुरंत, एक बार"},
    "TAB": {"en": "tablet", "kn": "ಮಾತ್ರೆ", "hi": "गोली"},
    "CAP": {"en": "capsule", "kn": "ಕ್ಯಾಪ್ಸೂಲ್", "hi": "कैप्सूल"},
    "SYP": {"en": "syrup", "kn": "ಸಿರಪ್", "hi": "सिरप"},
    "INJ": {"en": "injection", "kn": "ಇಂಜೆಕ್ಷನ್", "hi": "इंजेक्शन"},
}

# 1-0-1 style dosing patterns
DOSE_PATTERN_TEXT = {
    "en": "The pattern {p} usually means morning-afternoon-night counts as written by your doctor.",
    "kn": "{p} ಎಂಬ ಮಾದರಿ ಸಾಮಾನ್ಯವಾಗಿ ಬೆಳಿಗ್ಗೆ-ಮಧ್ಯಾಹ್ನ-ರಾತ್ರಿ ಎಷ್ಟು ಎಂದು ವೈದ್ಯರು ಬರೆದದ್ದನ್ನು ಸೂಚಿಸುತ್ತದೆ.",
    "hi": "{p} का पैटर्न आम तौर पर सुबह-दोपहर-रात की गिनती बताता है, जैसा डॉक्टर ने लिखा है।",
}

# --- Laboratory parameters ------------------------------------------------
LAB_PARAMETERS: dict[str, dict] = {
    "hemoglobin": {
        "aliases": ["hemoglobin", "haemoglobin", "hb", "hgb"],
        "en": "Hemoglobin carries oxygen in red blood cells. Low values are commonly seen in anaemia; high values are less common.",
        "kn": "ಹಿಮೋಗ್ಲೋಬಿನ್ ಕೆಂಪು ರಕ್ತಕಣಗಳಲ್ಲಿ ಆಮ್ಲಜನಕ ಸಾಗಿಸುತ್ತದೆ. ಕಡಿಮೆ ಇದ್ದರೆ ಸಾಮಾನ್ಯವಾಗಿ ರಕ್ತಹೀನತೆಯಲ್ಲಿ ಕಾಣುತ್ತದೆ.",
        "hi": "हीमोग्लोबिन लाल रक्त कोशिकाओं में ऑक्सीजन ले जाता है। कम होना आम तौर पर एनीमिया में दिखता है।",
    },
    "wbc": {
        "aliases": ["wbc", "total wbc", "white blood cells", "tlc", "total leucocyte count", "total leukocyte count"],
        "en": "White blood cells fight infection. High counts are often seen with infection or inflammation; low counts have many causes.",
        "kn": "ಬಿಳಿ ರಕ್ತಕಣಗಳು ಸೋಂಕಿನ ವಿರುದ್ಧ ಹೋರಾಡುತ್ತವೆ. ಹೆಚ್ಚಿದ್ದರೆ ಸೋಂಕು ಅಥವಾ ಉರಿಯೂತದಲ್ಲಿ ಕಾಣಬಹುದು.",
        "hi": "सफ़ेद रक्त कोशिकाएँ संक्रमण से लड़ती हैं। ज़्यादा होना अक्सर संक्रमण या सूजन में दिखता है।",
    },
    "platelets": {
        "aliases": ["platelets", "platelet count", "plt"],
        "en": "Platelets help blood clot. Low platelets can be seen in infections such as dengue; your doctor will judge how serious it is.",
        "kn": "ಪ್ಲೇಟ್‌ಲೆಟ್‌ಗಳು ರಕ್ತ ಹೆಪ್ಪುಗಟ್ಟಲು ಸಹಾಯ ಮಾಡುತ್ತವೆ. ಡೆಂಗ್ಯೂ ಮುಂತಾದ ಸೋಂಕುಗಳಲ್ಲಿ ಕಡಿಮೆಯಾಗಬಹುದು.",
        "hi": "प्लेटलेट्स खून जमने में मदद करते हैं। डेंगू जैसे संक्रमणों में कम हो सकते हैं।",
    },
    "fasting_glucose": {
        "aliases": ["fasting blood sugar", "fbs", "fasting glucose", "fasting plasma glucose", "fpg", "glucose fasting"],
        "en": "Blood sugar after not eating overnight. Higher values may suggest diabetes or pre-diabetes; a doctor confirms this.",
        "kn": "ರಾತ್ರಿ ಉಪವಾಸದ ನಂತರದ ರಕ್ತದ ಸಕ್ಕರೆ. ಹೆಚ್ಚಿದ್ದರೆ ಮಧುಮೇಹ ಅಥವಾ ಪೂರ್ವ-ಮಧುಮೇಹ ಸೂಚಿಸಬಹುದು.",
        "hi": "रात भर खाली पेट के बाद ब्लड शुगर। ज़्यादा होना डायबिटीज़ या प्री-डायबिटीज़ का संकेत हो सकता है।",
    },
    "pp_glucose": {
        "aliases": ["ppbs", "post prandial blood sugar", "postprandial glucose", "pp glucose", "glucose pp"],
        "en": "Blood sugar about 2 hours after a meal.",
        "kn": "ಊಟದ ಸುಮಾರು 2 ಗಂಟೆಗಳ ನಂತರದ ರಕ್ತದ ಸಕ್ಕರೆ.",
        "hi": "खाने के लगभग 2 घंटे बाद का ब्लड शुगर।",
    },
    "hba1c": {
        "aliases": ["hba1c", "glycated hemoglobin", "glycosylated hemoglobin", "a1c"],
        "en": "Average blood sugar over the last 2–3 months. Used to diagnose and monitor diabetes.",
        "kn": "ಕಳೆದ 2–3 ತಿಂಗಳ ಸರಾಸರಿ ರಕ್ತದ ಸಕ್ಕರೆ. ಮಧುಮೇಹ ಪತ್ತೆ ಮತ್ತು ನಿಗಾವಣೆಗೆ ಬಳಸುತ್ತಾರೆ.",
        "hi": "पिछले 2–3 महीनों का औसत ब्लड शुगर। डायबिटीज़ की जाँच और निगरानी में उपयोग होता है।",
    },
    "creatinine": {
        "aliases": ["creatinine", "serum creatinine", "s. creatinine"],
        "en": "A waste product cleared by the kidneys. Higher values can mean the kidneys are working less well.",
        "kn": "ಮೂತ್ರಪಿಂಡಗಳು ಹೊರಹಾಕುವ ತ್ಯಾಜ್ಯ. ಹೆಚ್ಚಿದ್ದರೆ ಮೂತ್ರಪಿಂಡದ ಕಾರ್ಯ ಕಡಿಮೆಯಾಗಿರಬಹುದು.",
        "hi": "किडनी द्वारा निकाला जाने वाला अपशिष्ट। ज़्यादा होना किडनी के कम काम करने का संकेत हो सकता है।",
    },
    "urea": {
        "aliases": ["urea", "blood urea", "bun", "blood urea nitrogen"],
        "en": "Another kidney-function marker; also affected by hydration and diet.",
        "kn": "ಮೂತ್ರಪಿಂಡ ಕಾರ್ಯದ ಇನ್ನೊಂದು ಸೂಚಕ; ನೀರಿನ ಸೇವನೆ ಮತ್ತು ಆಹಾರದಿಂದಲೂ ಬದಲಾಗುತ್ತದೆ.",
        "hi": "किडनी के काम का एक और संकेतक; पानी और खान-पान से भी बदलता है।",
    },
    "total_cholesterol": {
        "aliases": ["total cholesterol", "cholesterol", "t. cholesterol"],
        "en": "Fat in the blood. High levels raise long-term heart and stroke risk.",
        "kn": "ರಕ್ತದಲ್ಲಿನ ಕೊಬ್ಬು. ಹೆಚ್ಚಿದ್ದರೆ ದೀರ್ಘಾವಧಿಯಲ್ಲಿ ಹೃದಯ ಮತ್ತು ಪಾರ್ಶ್ವವಾಯು ಅಪಾಯ ಹೆಚ್ಚು.",
        "hi": "खून में वसा। ज़्यादा होने से लंबे समय में दिल और स्ट्रोक का खतरा बढ़ता है।",
    },
    "ldl": {
        "aliases": ["ldl", "ldl cholesterol", "ldl-c"],
        "en": "'Bad' cholesterol. Higher LDL is linked with heart disease risk.",
        "kn": "'ಕೆಟ್ಟ' ಕೊಲೆಸ್ಟ್ರಾಲ್. ಹೆಚ್ಚಿದ್ದರೆ ಹೃದಯ ರೋಗದ ಅಪಾಯ ಹೆಚ್ಚು.",
        "hi": "'खराब' कोलेस्ट्रॉल। ज़्यादा होना दिल की बीमारी के खतरे से जुड़ा है।",
    },
    "hdl": {
        "aliases": ["hdl", "hdl cholesterol", "hdl-c"],
        "en": "'Good' cholesterol. Low HDL is linked with higher heart risk.",
        "kn": "'ಒಳ್ಳೆಯ' ಕೊಲೆಸ್ಟ್ರಾಲ್. ಕಡಿಮೆ ಇದ್ದರೆ ಹೃದಯದ ಅಪಾಯ ಹೆಚ್ಚು.",
        "hi": "'अच्छा' कोलेस्ट्रॉल। कम होना दिल के ज़्यादा खतरे से जुड़ा है।",
    },
    "triglycerides": {
        "aliases": ["triglycerides", "tg", "triglyceride"],
        "en": "A type of blood fat affected by diet, sugar and alcohol.",
        "kn": "ಆಹಾರ, ಸಕ್ಕರೆ ಮತ್ತು ಮದ್ಯದಿಂದ ಪ್ರಭಾವಿತವಾಗುವ ರಕ್ತದ ಕೊಬ್ಬು.",
        "hi": "खाने, चीनी और शराब से प्रभावित होने वाली खून की वसा।",
    },
    "tsh": {
        "aliases": ["tsh", "thyroid stimulating hormone"],
        "en": "Thyroid control hormone. High TSH often suggests an underactive thyroid; low TSH an overactive one.",
        "kn": "ಥೈರಾಯ್ಡ್ ನಿಯಂತ್ರಕ ಹಾರ್ಮೋನ್. ಹೆಚ್ಚಿದ್ದರೆ ಥೈರಾಯ್ಡ್ ಕಡಿಮೆ ಕೆಲಸ ಮಾಡುತ್ತಿರಬಹುದು.",
        "hi": "थायरॉइड नियंत्रक हार्मोन। ज़्यादा होना अक्सर थायरॉइड के कम काम करने का संकेत है।",
    },
    "sgpt": {
        "aliases": ["sgpt", "alt", "alanine aminotransferase", "sgpt (alt)"],
        "en": "A liver enzyme. Raised levels can indicate liver irritation from many causes.",
        "kn": "ಯಕೃತ್ತಿನ ಕಿಣ್ವ. ಹೆಚ್ಚಿದ್ದರೆ ಯಕೃತ್ತಿಗೆ ತೊಂದರೆ ಇರಬಹುದು.",
        "hi": "लिवर का एंज़ाइम। बढ़ा होना लिवर पर असर का संकेत हो सकता है।",
    },
    "sgot": {
        "aliases": ["sgot", "ast", "aspartate aminotransferase", "sgot (ast)"],
        "en": "An enzyme found in the liver and muscles.",
        "kn": "ಯಕೃತ್ತು ಮತ್ತು ಸ್ನಾಯುಗಳಲ್ಲಿರುವ ಕಿಣ್ವ.",
        "hi": "लिवर और मांसपेशियों में पाया जाने वाला एंज़ाइम।",
    },
    "bilirubin": {
        "aliases": ["bilirubin", "total bilirubin", "s. bilirubin"],
        "en": "A yellow pigment processed by the liver. High levels can cause jaundice.",
        "kn": "ಯಕೃತ್ತು ಸಂಸ್ಕರಿಸುವ ಹಳದಿ ವರ್ಣದ್ರವ್ಯ. ಹೆಚ್ಚಿದ್ದರೆ ಕಾಮಾಲೆ ಆಗಬಹುದು.",
        "hi": "लिवर द्वारा संसाधित पीला पदार्थ। ज़्यादा होने से पीलिया हो सकता है।",
    },
    "vitamin_d": {
        "aliases": ["vitamin d", "25-oh vitamin d", "vit d", "25 hydroxy vitamin d"],
        "en": "Vitamin D supports bones and muscles. Low levels are common in India.",
        "kn": "ವಿಟಮಿನ್ ಡಿ ಮೂಳೆ ಮತ್ತು ಸ್ನಾಯುಗಳಿಗೆ ಸಹಾಯಕ. ಭಾರತದಲ್ಲಿ ಕಡಿಮೆ ಇರುವುದು ಸಾಮಾನ್ಯ.",
        "hi": "विटामिन डी हड्डियों और मांसपेशियों के लिए ज़रूरी है। भारत में इसकी कमी आम है।",
    },
    "vitamin_b12": {
        "aliases": ["vitamin b12", "b12", "vit b12", "cobalamin"],
        "en": "Needed for nerves and blood formation. Low levels can cause tiredness and tingling.",
        "kn": "ನರಗಳು ಮತ್ತು ರಕ್ತ ತಯಾರಿಕೆಗೆ ಅಗತ್ಯ. ಕಡಿಮೆ ಇದ್ದರೆ ಆಯಾಸ, ಜುಮ್ಮೆನ್ನುವಿಕೆ ಆಗಬಹುದು.",
        "hi": "नसों और खून बनने के लिए ज़रूरी। कमी से थकान और झुनझुनी हो सकती है।",
    },
}

GENERIC_PARAM_TEXT = {
    "en": "BoloSakhi does not have a simple explanation for this test. Please ask your doctor what it measures.",
    "kn": "ಈ ಪರೀಕ್ಷೆಗೆ ಬೋಲೋಸಖಿಯಲ್ಲಿ ಸರಳ ವಿವರಣೆ ಇಲ್ಲ. ಇದು ಏನನ್ನು ಅಳೆಯುತ್ತದೆ ಎಂದು ವೈದ್ಯರನ್ನು ಕೇಳಿ.",
    "hi": "इस जाँच के लिए बोलोसखी के पास सरल जानकारी नहीं है। यह क्या मापती है, डॉक्टर से पूछें।",
}


def lookup_lab(name: str) -> tuple[str | None, dict | None]:
    key = name.strip().lower().rstrip(":").strip()
    for pid, info in LAB_PARAMETERS.items():
        if key in info["aliases"]:
            return pid, info
    # Looser contains-match; prefer the longest alias so "glycated hemoglobin"
    # resolves to HbA1c rather than hemoglobin.
    best: tuple[int, str | None] = (0, None)
    for pid, info in LAB_PARAMETERS.items():
        for a in info["aliases"]:
            if len(a) > 3 and a in key and len(a) > best[0]:
                best = (len(a), pid)
    if best[1]:
        return best[1], LAB_PARAMETERS[best[1]]
    return None, None
