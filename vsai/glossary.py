"""Tiny Hindi/Hinglish -> English term bridge so non-English questions can retrieve the English evidence notes.

Deliberately small and literal; covers only topics that have evidence records. Native review pending.
"""
from .lang import normalize

_RAW = {
    # dengue / fever
    "डेंगू": "dengue", "dengue": "dengue", "बुखार": "fever", "bukhar": "fever", "bukhaar": "fever",
    "पेट": "abdominal belly stomach", "pet": "abdominal belly stomach", "दर्द": "pain", "dard": "pain",
    "उल्टी": "vomiting", "ulti": "vomiting", "खून": "bleeding blood", "khoon": "bleeding blood",
    "मसूड़ों": "gums bleeding", "masoodon": "gums bleeding", "नाक": "nose bleeding", "naak": "nose bleeding",
    "सुस्त": "drowsy lethargy", "sust": "drowsy lethargy", "पपीते": "papaya", "papite": "papaya",
    # diabetes
    "डायबिटीज": "diabetes", "मधुमेह": "diabetes", "diabetes": "diabetes", "sugar": "diabetes glucose",
    "शुगर": "diabetes glucose", "प्यास": "thirsty thirst", "pyaas": "thirsty thirst", "पेशाब": "urine urinate",
    "peshab": "urine urinate",
    # blood pressure
    "ब्लड प्रेशर": "blood pressure hypertension", "blood pressure": "blood pressure hypertension",
    "रक्तचाप": "blood pressure hypertension", "bp": "blood pressure hypertension",
    # TB / cough
    "टीबी": "tuberculosis", "tb": "tuberculosis", "क्षय": "tuberculosis", "खाँसी": "cough", "खांसी": "cough",
    "khansi": "cough", "khaansi": "cough",
    # diarrhoea
    "दस्त": "diarrhoea loose motions", "dast": "diarrhoea loose motions", "loose motion": "diarrhoea loose motions",
    "ओआरएस": "oral rehydration salts ORS", "ors": "oral rehydration salts ORS",
    "वज़न": "weight loss", "वजन": "weight loss", "wazan": "weight loss", "wajan": "weight loss",
    "थकान": "tired tiredness fatigue", "thakan": "tired tiredness fatigue",
    # medicines / general
    "दवा": "medicine medication", "dawai": "medicine medication", "dawa": "medicine medication",
    "गर्भवती": "pregnant pregnancy", "garbhwati": "pregnant pregnancy", "बच्चे": "child children", "bachche": "child children",
}
GLOSSARY = {normalize(k): v for k, v in _RAW.items()}


def expand(text: str) -> str:
    """Return the text plus English equivalents of any known Hindi/Hinglish terms found in it."""
    t = normalize(text)
    extra = [en for key, en in GLOSSARY.items() if key in t.split() or (" " in key and key in t)]
    return text + " " + " ".join(extra)
