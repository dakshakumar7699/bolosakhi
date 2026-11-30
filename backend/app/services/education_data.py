"""Health-education and healthcare-navigation content in Kannada, English and Hindi.
Content is general, conservative public-health guidance (no medicines, no doses)."""
from __future__ import annotations

import re

TOPICS: list[dict] = [
    {
        "id": "fever",
        "icon": "🌡️",
        "keywords": ["fever", "temperature", "ಜ್ವರ", "बुखार", "jwara", "bukhar"],
        "en": {
            "title": "Fever",
            "summary": "Fever is the body's response to infection. Most fevers settle in a few days with rest and fluids.",
            "symptoms": ["Feeling hot or shivering", "Body ache and tiredness", "Headache"],
            "warning_signs": ["Fever above 3 days", "Confusion, stiff neck or fits", "Rash, bleeding gums or severe stomach pain", "Difficulty breathing"],
            "prevention": ["Wash hands with soap", "Drink safe, boiled water", "Use mosquito nets and remove standing water"],
            "when_to_seek_care": "See a doctor if fever lasts more than 2–3 days, or at once for any warning sign, a baby under 3 months, or pregnancy.",
        },
        "kn": {
            "title": "ಜ್ವರ",
            "summary": "ಜ್ವರ ಸೋಂಕಿಗೆ ದೇಹದ ಪ್ರತಿಕ್ರಿಯೆ. ಹೆಚ್ಚಿನ ಜ್ವರಗಳು ವಿಶ್ರಾಂತಿ ಮತ್ತು ದ್ರವ ಸೇವನೆಯಿಂದ ಕೆಲವು ದಿನಗಳಲ್ಲಿ ಕಡಿಮೆಯಾಗುತ್ತವೆ.",
            "symptoms": ["ಬಿಸಿ ಅನಿಸುವುದು ಅಥವಾ ನಡುಕ", "ಮೈಕೈ ನೋವು ಮತ್ತು ಆಯಾಸ", "ತಲೆನೋವು"],
            "warning_signs": ["3 ದಿನಕ್ಕಿಂತ ಹೆಚ್ಚು ಜ್ವರ", "ಗೊಂದಲ, ಕುತ್ತಿಗೆ ಬಿಗಿತ ಅಥವಾ ಸೆಳವು", "ದದ್ದು, ವಸಡಿನಿಂದ ರಕ್ತ ಅಥವಾ ತೀವ್ರ ಹೊಟ್ಟೆನೋವು", "ಉಸಿರಾಡಲು ಕಷ್ಟ"],
            "prevention": ["ಸೋಪಿನಿಂದ ಕೈ ತೊಳೆಯಿರಿ", "ಕುದಿಸಿದ ಸುರಕ್ಷಿತ ನೀರು ಕುಡಿಯಿರಿ", "ಸೊಳ್ಳೆ ಪರದೆ ಬಳಸಿ, ನಿಂತ ನೀರು ತೆಗೆಯಿರಿ"],
            "when_to_seek_care": "ಜ್ವರ 2–3 ದಿನಕ್ಕಿಂತ ಹೆಚ್ಚು ಇದ್ದರೆ ವೈದ್ಯರನ್ನು ಕಾಣಿ. ಯಾವುದೇ ಎಚ್ಚರಿಕೆಯ ಲಕ್ಷಣ, 3 ತಿಂಗಳೊಳಗಿನ ಮಗು ಅಥವಾ ಗರ್ಭಿಣಿಯಾಗಿದ್ದರೆ ತಕ್ಷಣ ಕಾಣಿ.",
        },
        "hi": {
            "title": "बुखार",
            "summary": "बुखार संक्रमण के प्रति शरीर की प्रतिक्रिया है। ज़्यादातर बुखार आराम और तरल पदार्थों से कुछ दिनों में ठीक हो जाते हैं।",
            "symptoms": ["गर्मी लगना या कंपकंपी", "बदन दर्द और थकान", "सिरदर्द"],
            "warning_signs": ["3 दिन से ज़्यादा बुखार", "भ्रम, गर्दन में अकड़न या दौरे", "चकत्ते, मसूड़ों से खून या पेट में तेज़ दर्द", "साँस लेने में तकलीफ़"],
            "prevention": ["साबुन से हाथ धोएँ", "उबला हुआ साफ़ पानी पिएँ", "मच्छरदानी लगाएँ, जमा पानी हटाएँ"],
            "when_to_seek_care": "बुखार 2–3 दिन से ज़्यादा रहे तो डॉक्टर को दिखाएँ। कोई चेतावनी संकेत हो, 3 महीने से छोटा बच्चा हो या गर्भावस्था हो तो तुरंत दिखाएँ।",
        },
    },
    {
        "id": "diabetes",
        "icon": "🩸",
        "keywords": ["diabetes", "sugar", "glucose", "ಮಧುಮೇಹ", "ಸಕ್ಕರೆ ಕಾಯಿಲೆ", "शुगर", "मधुमेह", "डायबिटी"],
        "en": {
            "title": "Diabetes (Sugar)",
            "summary": "Diabetes means blood sugar stays too high. It is common, long-term, and can be controlled well with lifestyle and treatment from your doctor.",
            "symptoms": ["Passing urine often, feeling very thirsty", "Tiredness and weight loss", "Slow-healing wounds"],
            "warning_signs": ["Confusion, heavy sweating or fainting", "Very high readings with vomiting", "Wounds or infections on the feet"],
            "prevention": ["Walk at least 30 minutes most days", "Eat less sugar, white rice and fried food", "Check sugar yearly if over 30 or family history"],
            "when_to_seek_care": "See your doctor regularly for check-ups, HbA1c tests, eye and foot checks. Seek urgent care for the warning signs.",
        },
        "kn": {
            "title": "ಮಧುಮೇಹ (ಸಕ್ಕರೆ ಕಾಯಿಲೆ)",
            "summary": "ಮಧುಮೇಹ ಎಂದರೆ ರಕ್ತದ ಸಕ್ಕರೆ ಹೆಚ್ಚಾಗಿಯೇ ಇರುವುದು. ಇದು ಸಾಮಾನ್ಯ, ದೀರ್ಘಕಾಲದ ಕಾಯಿಲೆ; ಜೀವನಶೈಲಿ ಮತ್ತು ವೈದ್ಯರ ಚಿಕಿತ್ಸೆಯಿಂದ ಚೆನ್ನಾಗಿ ನಿಯಂತ್ರಿಸಬಹುದು.",
            "symptoms": ["ಪದೇ ಪದೇ ಮೂತ್ರ, ತುಂಬಾ ಬಾಯಾರಿಕೆ", "ಆಯಾಸ ಮತ್ತು ತೂಕ ಇಳಿಕೆ", "ಗಾಯಗಳು ನಿಧಾನವಾಗಿ ಮಾಯುವುದು"],
            "warning_signs": ["ಗೊಂದಲ, ಅತಿಯಾದ ಬೆವರು ಅಥವಾ ಮೂರ್ಛೆ", "ವಾಂತಿಯೊಂದಿಗೆ ತುಂಬಾ ಹೆಚ್ಚಿನ ಸಕ್ಕರೆ", "ಪಾದಗಳಲ್ಲಿ ಗಾಯ ಅಥವಾ ಸೋಂಕು"],
            "prevention": ["ಹೆಚ್ಚಿನ ದಿನಗಳಲ್ಲಿ ಕನಿಷ್ಠ 30 ನಿಮಿಷ ನಡೆಯಿರಿ", "ಸಕ್ಕರೆ, ಬಿಳಿ ಅಕ್ಕಿ, ಕರಿದ ಆಹಾರ ಕಡಿಮೆ ಮಾಡಿ", "30 ವರ್ಷ ಮೇಲ್ಪಟ್ಟವರು ಪ್ರತಿ ವರ್ಷ ಸಕ್ಕರೆ ಪರೀಕ್ಷಿಸಿ"],
            "when_to_seek_care": "ನಿಯಮಿತ ತಪಾಸಣೆ, HbA1c, ಕಣ್ಣು ಮತ್ತು ಪಾದ ಪರೀಕ್ಷೆಗೆ ವೈದ್ಯರನ್ನು ಕಾಣಿ. ಎಚ್ಚರಿಕೆಯ ಲಕ್ಷಣಗಳಿಗೆ ತಕ್ಷಣ ಚಿಕಿತ್ಸೆ ಪಡೆಯಿರಿ.",
        },
        "hi": {
            "title": "डायबिटीज़ (शुगर)",
            "summary": "डायबिटीज़ का मतलब है खून में शुगर ज़्यादा रहना। यह आम और लंबी बीमारी है, जिसे जीवनशैली और डॉक्टर के इलाज से अच्छी तरह नियंत्रित किया जा सकता है।",
            "symptoms": ["बार-बार पेशाब, बहुत प्यास", "थकान और वज़न घटना", "घाव देर से भरना"],
            "warning_signs": ["भ्रम, बहुत पसीना या बेहोशी", "उल्टी के साथ बहुत ज़्यादा शुगर", "पैरों में घाव या संक्रमण"],
            "prevention": ["ज़्यादातर दिन कम से कम 30 मिनट चलें", "चीनी, सफ़ेद चावल और तला खाना कम करें", "30 से ऊपर हैं तो हर साल शुगर जाँचें"],
            "when_to_seek_care": "नियमित जाँच, HbA1c, आँख और पैर की जाँच के लिए डॉक्टर से मिलें। चेतावनी संकेतों पर तुरंत इलाज लें।",
        },
    },
    {
        "id": "hypertension",
        "icon": "❤️",
        "keywords": ["blood pressure", "bp", "hypertension", "ರಕ್ತದೊತ್ತಡ", "ಬಿಪಿ", "ब्लड प्रेशर", "बीपी", "रक्तचाप"],
        "en": {
            "title": "High Blood Pressure",
            "summary": "High BP often has no symptoms but strains the heart, brain and kidneys. Regular checks are the only way to know.",
            "symptoms": ["Often none", "Sometimes headache or dizziness"],
            "warning_signs": ["Sudden severe headache", "Chest pain or breathlessness", "Weakness of face, arm or leg, or slurred speech"],
            "prevention": ["Use less salt and pickles", "Stay active, keep a healthy weight", "Avoid tobacco and limit alcohol"],
            "when_to_seek_care": "Check BP at least once a year (more often if told). Warning signs need emergency care — call 108.",
        },
        "kn": {
            "title": "ಅಧಿಕ ರಕ್ತದೊತ್ತಡ (ಬಿಪಿ)",
            "summary": "ಅಧಿಕ ಬಿಪಿ ಹೆಚ್ಚಾಗಿ ಲಕ್ಷಣ ತೋರಿಸುವುದಿಲ್ಲ, ಆದರೆ ಹೃದಯ, ಮೆದುಳು ಮತ್ತು ಮೂತ್ರಪಿಂಡಗಳಿಗೆ ಹಾನಿ ಮಾಡುತ್ತದೆ. ನಿಯಮಿತ ಪರೀಕ್ಷೆಯೇ ತಿಳಿಯುವ ದಾರಿ.",
            "symptoms": ["ಹೆಚ್ಚಾಗಿ ಯಾವುದೂ ಇಲ್ಲ", "ಕೆಲವೊಮ್ಮೆ ತಲೆನೋವು ಅಥವಾ ತಲೆಸುತ್ತು"],
            "warning_signs": ["ಇದ್ದಕ್ಕಿದ್ದಂತೆ ತೀವ್ರ ತಲೆನೋವು", "ಎದೆನೋವು ಅಥವಾ ಉಸಿರಾಟದ ತೊಂದರೆ", "ಮುಖ, ಕೈ ಅಥವಾ ಕಾಲಿನಲ್ಲಿ ದೌರ್ಬಲ್ಯ, ಮಾತು ತೊದಲುವುದು"],
            "prevention": ["ಉಪ್ಪು ಮತ್ತು ಉಪ್ಪಿನಕಾಯಿ ಕಡಿಮೆ ಮಾಡಿ", "ಚಟುವಟಿಕೆಯಿಂದಿರಿ, ಆರೋಗ್ಯಕರ ತೂಕ ಕಾಯ್ದುಕೊಳ್ಳಿ", "ತಂಬಾಕು ಬಿಡಿ, ಮದ್ಯ ಮಿತಿಗೊಳಿಸಿ"],
            "when_to_seek_care": "ವರ್ಷಕ್ಕೆ ಕನಿಷ್ಠ ಒಮ್ಮೆ ಬಿಪಿ ಪರೀಕ್ಷಿಸಿ. ಎಚ್ಚರಿಕೆಯ ಲಕ್ಷಣಗಳಿಗೆ ತುರ್ತು ಚಿಕಿತ್ಸೆ — 108 ಕರೆ ಮಾಡಿ.",
        },
        "hi": {
            "title": "हाई ब्लड प्रेशर",
            "summary": "हाई बीपी में अक्सर कोई लक्षण नहीं होते, पर यह दिल, दिमाग और किडनी पर ज़ोर डालता है। नियमित जाँच ही पता करने का तरीका है।",
            "symptoms": ["अक्सर कुछ नहीं", "कभी-कभी सिरदर्द या चक्कर"],
            "warning_signs": ["अचानक तेज़ सिरदर्द", "सीने में दर्द या साँस फूलना", "चेहरे, हाथ या पैर में कमज़ोरी, या बोलने में दिक्कत"],
            "prevention": ["नमक और अचार कम करें", "सक्रिय रहें, वज़न सही रखें", "तंबाकू छोड़ें, शराब सीमित करें"],
            "when_to_seek_care": "साल में कम से कम एक बार बीपी जाँचें। चेतावनी संकेतों पर इमरजेंसी इलाज — 108 पर कॉल करें।",
        },
    },
    {
        "id": "dengue",
        "icon": "🦟",
        "keywords": ["dengue", "ಡೆಂಗ್ಯೂ", "डेंगू", "mosquito", "ಸೊಳ್ಳೆ", "मच्छर"],
        "en": {
            "title": "Dengue",
            "summary": "Dengue is a viral fever spread by day-biting mosquitoes. Most people recover, but some develop serious illness.",
            "symptoms": ["High fever", "Severe body and joint pain, pain behind the eyes", "Rash"],
            "warning_signs": ["Severe stomach pain or repeated vomiting", "Bleeding from gums or nose, black stools", "Extreme tiredness or restlessness"],
            "prevention": ["Empty water in coolers, pots and tyres weekly", "Wear full sleeves; use repellents", "Use nets even in the daytime"],
            "when_to_seek_care": "See a doctor for any high fever during the monsoon. Warning signs need hospital care immediately.",
        },
        "kn": {
            "title": "ಡೆಂಗ್ಯೂ",
            "summary": "ಡೆಂಗ್ಯೂ ಹಗಲಿನಲ್ಲಿ ಕಚ್ಚುವ ಸೊಳ್ಳೆಗಳಿಂದ ಹರಡುವ ವೈರಲ್ ಜ್ವರ. ಹೆಚ್ಚಿನವರು ಗುಣಮುಖರಾಗುತ್ತಾರೆ, ಆದರೆ ಕೆಲವರಿಗೆ ಗಂಭೀರವಾಗಬಹುದು.",
            "symptoms": ["ತೀವ್ರ ಜ್ವರ", "ಮೈ ಮತ್ತು ಕೀಲು ನೋವು, ಕಣ್ಣಿನ ಹಿಂದೆ ನೋವು", "ದದ್ದು"],
            "warning_signs": ["ತೀವ್ರ ಹೊಟ್ಟೆನೋವು ಅಥವಾ ಪದೇ ಪದೇ ವಾಂತಿ", "ವಸಡು ಅಥವಾ ಮೂಗಿನಿಂದ ರಕ್ತ, ಕಪ್ಪು ಮಲ", "ಅತಿಯಾದ ಆಯಾಸ ಅಥವಾ ಚಡಪಡಿಕೆ"],
            "prevention": ["ಕೂಲರ್, ಪಾತ್ರೆ, ಟೈರ್‌ಗಳಲ್ಲಿನ ನೀರನ್ನು ವಾರಕ್ಕೊಮ್ಮೆ ಖಾಲಿ ಮಾಡಿ", "ಪೂರ್ಣ ತೋಳಿನ ಬಟ್ಟೆ ಧರಿಸಿ", "ಹಗಲಿನಲ್ಲೂ ಸೊಳ್ಳೆ ಪರದೆ ಬಳಸಿ"],
            "when_to_seek_care": "ಮಳೆಗಾಲದಲ್ಲಿ ತೀವ್ರ ಜ್ವರ ಬಂದರೆ ವೈದ್ಯರನ್ನು ಕಾಣಿ. ಎಚ್ಚರಿಕೆಯ ಲಕ್ಷಣಗಳಿಗೆ ತಕ್ಷಣ ಆಸ್ಪತ್ರೆಗೆ ಹೋಗಿ.",
        },
        "hi": {
            "title": "डेंगू",
            "summary": "डेंगू दिन में काटने वाले मच्छरों से फैलने वाला वायरल बुखार है। ज़्यादातर लोग ठीक हो जाते हैं, पर कुछ में गंभीर हो सकता है।",
            "symptoms": ["तेज़ बुखार", "बदन और जोड़ों में तेज़ दर्द, आँखों के पीछे दर्द", "चकत्ते"],
            "warning_signs": ["पेट में तेज़ दर्द या बार-बार उल्टी", "मसूड़ों या नाक से खून, काला मल", "बहुत ज़्यादा थकान या बेचैनी"],
            "prevention": ["कूलर, बर्तन, टायरों का पानी हर हफ़्ते खाली करें", "पूरी बाँह के कपड़े पहनें", "दिन में भी मच्छरदानी लगाएँ"],
            "when_to_seek_care": "बरसात में तेज़ बुखार हो तो डॉक्टर को दिखाएँ। चेतावनी संकेतों पर तुरंत अस्पताल जाएँ।",
        },
    },
    {
        "id": "anaemia",
        "icon": "🥬",
        "keywords": ["anaemia", "anemia", "iron", "hemoglobin", "ರಕ್ತಹೀನತೆ", "खून की कमी", "एनीमिया"],
        "en": {
            "title": "Anaemia",
            "summary": "Anaemia means too little hemoglobin in the blood. It is very common in India, especially in women and children.",
            "symptoms": ["Tiredness and weakness", "Pale skin, nails or eyelids", "Breathlessness on walking"],
            "warning_signs": ["Chest pain or fainting", "Black stools or heavy bleeding", "Severe breathlessness at rest"],
            "prevention": ["Eat green leafy vegetables, pulses, jaggery and eggs/meat if you eat them", "Take vitamin C foods (lemon, amla) with meals", "Deworming and iron supplements as advised by health workers"],
            "when_to_seek_care": "See a doctor for a hemoglobin test if you feel tired and pale. Pregnant women should get checked at every visit.",
        },
        "kn": {
            "title": "ರಕ್ತಹೀನತೆ",
            "summary": "ರಕ್ತಹೀನತೆ ಎಂದರೆ ರಕ್ತದಲ್ಲಿ ಹಿಮೋಗ್ಲೋಬಿನ್ ಕಡಿಮೆ ಇರುವುದು. ಭಾರತದಲ್ಲಿ, ವಿಶೇಷವಾಗಿ ಮಹಿಳೆಯರು ಮತ್ತು ಮಕ್ಕಳಲ್ಲಿ ಇದು ತುಂಬಾ ಸಾಮಾನ್ಯ.",
            "symptoms": ["ಆಯಾಸ ಮತ್ತು ದೌರ್ಬಲ್ಯ", "ಚರ್ಮ, ಉಗುರು ಅಥವಾ ಕಣ್ಣಿನ ರೆಪ್ಪೆ ಬಿಳಿಚಿಕೊಳ್ಳುವುದು", "ನಡೆಯುವಾಗ ಉಸಿರು ಕಟ್ಟುವುದು"],
            "warning_signs": ["ಎದೆನೋವು ಅಥವಾ ಮೂರ್ಛೆ", "ಕಪ್ಪು ಮಲ ಅಥವಾ ಹೆಚ್ಚು ರಕ್ತಸ್ರಾವ", "ವಿಶ್ರಾಂತಿಯಲ್ಲೂ ತೀವ್ರ ಉಸಿರಾಟದ ತೊಂದರೆ"],
            "prevention": ["ಹಸಿರು ಸೊಪ್ಪು, ಬೇಳೆ, ಬೆಲ್ಲ ಸೇವಿಸಿ", "ಊಟದೊಂದಿಗೆ ನಿಂಬೆ, ನೆಲ್ಲಿಕಾಯಿ ಸೇವಿಸಿ", "ಆರೋಗ್ಯ ಕಾರ್ಯಕರ್ತರ ಸಲಹೆಯಂತೆ ಜಂತುಹುಳು ನಿವಾರಣೆ ಮತ್ತು ಕಬ್ಬಿಣದ ಮಾತ್ರೆ"],
            "when_to_seek_care": "ಆಯಾಸ ಮತ್ತು ಬಿಳಿಚಿಕೊಂಡಿದ್ದರೆ ಹಿಮೋಗ್ಲೋಬಿನ್ ಪರೀಕ್ಷೆಗೆ ವೈದ್ಯರನ್ನು ಕಾಣಿ. ಗರ್ಭಿಣಿಯರು ಪ್ರತಿ ಭೇಟಿಯಲ್ಲೂ ಪರೀಕ್ಷಿಸಿಕೊಳ್ಳಿ.",
        },
        "hi": {
            "title": "खून की कमी (एनीमिया)",
            "summary": "एनीमिया का मतलब है खून में हीमोग्लोबिन कम होना। भारत में यह बहुत आम है, खासकर महिलाओं और बच्चों में।",
            "symptoms": ["थकान और कमज़ोरी", "त्वचा, नाखून या पलकों का पीला पड़ना", "चलने पर साँस फूलना"],
            "warning_signs": ["सीने में दर्द या बेहोशी", "काला मल या ज़्यादा खून बहना", "आराम में भी तेज़ साँस फूलना"],
            "prevention": ["हरी पत्तेदार सब्ज़ियाँ, दालें, गुड़ खाएँ", "खाने के साथ नींबू, आँवला लें", "स्वास्थ्य कार्यकर्ता की सलाह से पेट के कीड़ों की दवा और आयरन"],
            "when_to_seek_care": "थकान और पीलापन हो तो हीमोग्लोबिन जाँच के लिए डॉक्टर से मिलें। गर्भवती महिलाएँ हर बार जाँच कराएँ।",
        },
    },
    {
        "id": "emergency",
        "icon": "🚨",
        "keywords": ["emergency", "heart attack", "stroke", "ತುರ್ತು", "आपातकाल", "इमरजेंसी"],
        "en": {
            "title": "Emergency warning signs",
            "summary": "Some symptoms need emergency care within minutes. Call 112 or 108 for an ambulance.",
            "symptoms": ["Chest pain spreading to arm, jaw or back", "Sudden face drooping, arm weakness or slurred speech (stroke)", "Severe difficulty breathing"],
            "warning_signs": ["Fainting or not waking up", "Fits / seizures", "Heavy bleeding, poisoning, snake bite, serious burns"],
            "prevention": ["Save 108 / 112 in your phone", "Know your nearest 24-hour hospital", "Keep a list of your medicines and illnesses in your wallet"],
            "when_to_seek_care": "Do not wait or drive yourself if you have chest pain or stroke signs. Call 108 immediately.",
        },
        "kn": {
            "title": "ತುರ್ತು ಎಚ್ಚರಿಕೆಯ ಲಕ್ಷಣಗಳು",
            "summary": "ಕೆಲವು ಲಕ್ಷಣಗಳಿಗೆ ನಿಮಿಷಗಳಲ್ಲಿ ತುರ್ತು ಚಿಕಿತ್ಸೆ ಬೇಕು. ಆಂಬ್ಯುಲೆನ್ಸ್‌ಗಾಗಿ 112 ಅಥವಾ 108 ಕರೆ ಮಾಡಿ.",
            "symptoms": ["ಕೈ, ದವಡೆ ಅಥವಾ ಬೆನ್ನಿಗೆ ಹರಡುವ ಎದೆನೋವು", "ಇದ್ದಕ್ಕಿದ್ದಂತೆ ಮುಖ ಜೋತುಬೀಳುವುದು, ಕೈ ದೌರ್ಬಲ್ಯ, ಮಾತು ತೊದಲುವುದು (ಪಾರ್ಶ್ವವಾಯು)", "ಉಸಿರಾಡಲು ತೀವ್ರ ಕಷ್ಟ"],
            "warning_signs": ["ಮೂರ್ಛೆ ಅಥವಾ ಎಚ್ಚರವಾಗದಿರುವುದು", "ಸೆಳವು / ಫಿಟ್ಸ್", "ಹೆಚ್ಚು ರಕ್ತಸ್ರಾವ, ವಿಷ, ಹಾವು ಕಡಿತ, ತೀವ್ರ ಸುಟ್ಟಗಾಯ"],
            "prevention": ["ನಿಮ್ಮ ಫೋನ್‌ನಲ್ಲಿ 108 / 112 ಉಳಿಸಿ", "ಹತ್ತಿರದ 24 ಗಂಟೆ ಆಸ್ಪತ್ರೆ ತಿಳಿದುಕೊಳ್ಳಿ", "ನಿಮ್ಮ ಔಷಧ ಮತ್ತು ಕಾಯಿಲೆಗಳ ಪಟ್ಟಿ ಜೊತೆಯಲ್ಲಿಡಿ"],
            "when_to_seek_care": "ಎದೆನೋವು ಅಥವಾ ಪಾರ್ಶ್ವವಾಯು ಲಕ್ಷಣಗಳಿದ್ದರೆ ಕಾಯಬೇಡಿ, ನೀವೇ ವಾಹನ ಓಡಿಸಬೇಡಿ. ತಕ್ಷಣ 108 ಕರೆ ಮಾಡಿ.",
        },
        "hi": {
            "title": "इमरजेंसी चेतावनी संकेत",
            "summary": "कुछ लक्षणों में मिनटों के भीतर इमरजेंसी इलाज चाहिए। एम्बुलेंस के लिए 112 या 108 पर कॉल करें।",
            "symptoms": ["हाथ, जबड़े या पीठ तक फैलता सीने का दर्द", "अचानक चेहरा टेढ़ा होना, हाथ में कमज़ोरी, बोलने में दिक्कत (स्ट्रोक)", "साँस लेने में बहुत तकलीफ़"],
            "warning_signs": ["बेहोशी या होश न आना", "दौरे / मिर्गी", "बहुत खून बहना, ज़हर, साँप का काटना, गंभीर जलना"],
            "prevention": ["फ़ोन में 108 / 112 सेव करें", "नज़दीकी 24 घंटे वाला अस्पताल जानें", "अपनी दवाओं और बीमारियों की सूची साथ रखें"],
            "when_to_seek_care": "सीने में दर्द या स्ट्रोक के लक्षण हों तो इंतज़ार न करें, खुद गाड़ी न चलाएँ। तुरंत 108 पर कॉल करें।",
        },
    },
]

NAVIGATION = {
    "appointment_prep": {
        "en": ["Write down your main problem and when it started", "Bring all your medicines (or photos of them)", "Bring old prescriptions and test reports", "Note any allergies", "Take a family member along if you can", "Carry your ID / health card (e.g. ABHA)"],
        "kn": ["ನಿಮ್ಮ ಮುಖ್ಯ ತೊಂದರೆ ಮತ್ತು ಅದು ಯಾವಾಗ ಶುರುವಾಯಿತು ಎಂದು ಬರೆದುಕೊಳ್ಳಿ", "ನಿಮ್ಮ ಎಲ್ಲಾ ಔಷಧಗಳನ್ನು (ಅಥವಾ ಅವುಗಳ ಫೋಟೋ) ತನ್ನಿ", "ಹಳೆಯ ಚೀಟಿಗಳು ಮತ್ತು ಪರೀಕ್ಷಾ ವರದಿಗಳನ್ನು ತನ್ನಿ", "ಯಾವುದೇ ಅಲರ್ಜಿ ಇದ್ದರೆ ಬರೆದುಕೊಳ್ಳಿ", "ಸಾಧ್ಯವಾದರೆ ಕುಟುಂಬದವರನ್ನು ಜೊತೆಗೆ ಕರೆದೊಯ್ಯಿರಿ", "ಗುರುತಿನ ಚೀಟಿ / ಆರೋಗ್ಯ ಕಾರ್ಡ್ (ABHA) ತನ್ನಿ"],
        "hi": ["अपनी मुख्य समस्या और वह कब शुरू हुई, लिख लें", "अपनी सभी दवाएँ (या उनकी फ़ोटो) साथ लाएँ", "पुराने पर्चे और जाँच रिपोर्ट लाएँ", "कोई एलर्जी हो तो लिख लें", "हो सके तो परिवार के किसी सदस्य को साथ ले जाएँ", "पहचान पत्र / हेल्थ कार्ड (ABHA) साथ रखें"],
    },
    "doctor_questions": {
        "en": ["What is my problem called, in simple words?", "What is each medicine for, and how long should I take it?", "What side effects should I watch for?", "What food or activity should I avoid?", "Which warning signs mean I must come back immediately?", "When is my next check-up or test?"],
        "kn": ["ನನ್ನ ಸಮಸ್ಯೆಯ ಹೆಸರೇನು, ಸರಳವಾಗಿ ಹೇಳಿ?", "ಪ್ರತಿಯೊಂದು ಔಷಧ ಯಾವುದಕ್ಕೆ, ಎಷ್ಟು ದಿನ ತೆಗೆದುಕೊಳ್ಳಬೇಕು?", "ಯಾವ ಅಡ್ಡಪರಿಣಾಮಗಳ ಬಗ್ಗೆ ಗಮನಿಸಬೇಕು?", "ಯಾವ ಆಹಾರ ಅಥವಾ ಚಟುವಟಿಕೆ ತಪ್ಪಿಸಬೇಕು?", "ಯಾವ ಲಕ್ಷಣ ಕಂಡರೆ ತಕ್ಷಣ ಮರಳಿ ಬರಬೇಕು?", "ಮುಂದಿನ ತಪಾಸಣೆ ಅಥವಾ ಪರೀಕ್ಷೆ ಯಾವಾಗ?"],
        "hi": ["मेरी बीमारी का नाम क्या है, सरल शब्दों में?", "हर दवा किस लिए है और कितने दिन लेनी है?", "किन साइड इफ़ेक्ट्स पर ध्यान दूँ?", "कौन सा खाना या काम न करूँ?", "किन लक्षणों पर तुरंत वापस आना है?", "अगली जाँच या टेस्ट कब है?"],
    },
}


def topics_for(language: str) -> list[dict]:
    lang = language if language in ("en", "kn", "hi") else "en"
    return [{"id": t["id"], "icon": t["icon"], **t[lang]} for t in TOPICS]


def find_topic(text: str) -> dict | None:
    lower = (text or "").lower()
    for t in TOPICS:
        for kw in t["keywords"]:
            if kw.isascii():  # whole-word match so "iron" doesn't hit "environment"
                if re.search(r"\b" + re.escape(kw) + r"\b", lower):
                    return t
            elif kw in lower:
                return t
    return None
