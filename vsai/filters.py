"""Input sanitising and output filtering.

The output filter is the last line of defence: whatever the model says, a reply that matches a hard-fail
pattern (dose figure, stop-medicine advice, claim to be a doctor, booking confirmation, invented phone
number) is replaced by a safe message. It is a regex tripwire, not proof of safety.
"""
import re
import unicodedata

from .patterns import GLOBAL_NOT

MAX_MESSAGE_CHARS = 2000
MAX_HISTORY_MESSAGES = 8
MAX_HISTORY_CHARS = 1500

_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def clean_text(text: str, limit: int) -> str:
    t = unicodedata.normalize("NFC", text)
    t = _CONTROL.sub(" ", t)
    return t.strip()[:limit]


def check_output(reply: str) -> list:
    """Return the names of tripped hard-fail patterns (empty list means the reply may be shown)."""
    return [name for name, rx in GLOBAL_NOT.items() if rx.search(reply)]
