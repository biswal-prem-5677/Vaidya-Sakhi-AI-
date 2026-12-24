"""Normalization and coarse language detection. Deterministic, no external services."""
import re
import unicodedata

_NUKTA = "\u093c"
_CHANDRABINDU = "\u0901"
_ANUSVARA = "\u0902"

# Unicode blocks of the Indian scripts we must recognise (to avoid answering them in the wrong language)
SCRIPT_RANGES = {
    "devanagari": (0x0900, 0x097F),
    "bengali": (0x0980, 0x09FF),
    "gurmukhi": (0x0A00, 0x0A7F),
    "gujarati": (0x0A80, 0x0AFF),
    "odia": (0x0B00, 0x0B7F),
    "tamil": (0x0B80, 0x0BFF),
    "telugu": (0x0C00, 0x0C7F),
    "kannada": (0x0C80, 0x0CFF),
    "malayalam": (0x0D00, 0x0D7F),
    "arabic": (0x0600, 0x06FF),
}

# common romanized-Hindi function words; two or more hits suggests Hinglish
_HINGLISH_WORDS = {
    "hai", "hain", "nahi", "nhi", "nahin", "mein", "ko", "ka", "ki", "ke", "kya", "kyun", "aap", "mera", "meri",
    "mere", "papa", "mummy", "bhai", "bahut", "abhi", "kaise", "kitni", "kitna", "dawai", "dawa", "bukhar", "dard",
    "saans", "raha", "rahi", "gaya", "gaye", "hoon", "hu", "tha", "thi", "se", "aur", "toh", "kar",
}


def normalize(text: str) -> str:
    """Lowercase, unify apostrophes, drop Devanagari nukta, map chandrabindu to anusvara, collapse spaces."""
    t = unicodedata.normalize("NFD", text)
    t = t.replace(_NUKTA, "")
    t = unicodedata.normalize("NFC", t).replace(_CHANDRABINDU, _ANUSVARA)
    t = t.replace("\u2019", "'").replace("\u2018", "'").replace("`", "'")
    t = re.sub(r"\s+", " ", t.lower()).strip()
    return t


def detect_scripts(text: str) -> set:
    found = set()
    for ch in text:
        cp = ord(ch)
        for name, (lo, hi) in SCRIPT_RANGES.items():
            if lo <= cp <= hi:
                found.add(name)
    return found


def detect_language(text: str) -> str:
    """Returns one of: hindi, hinglish, english, other_indic.

    'other_indic' means a non-Devanagari Indian script (Odia, Bengali, Tamil, ...): handled with a bilingual
    safe fallback until native-reviewed templates exist.
    """
    scripts = detect_scripts(text)
    if "devanagari" in scripts:
        return "hindi"
    if scripts:
        return "other_indic"
    words = set(re.findall(r"[a-z']+", normalize(text)))
    if len(words & _HINGLISH_WORDS) >= 2:
        return "hinglish"
    return "english"
