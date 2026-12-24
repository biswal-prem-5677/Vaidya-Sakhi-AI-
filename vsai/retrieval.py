"""Tiny dependency-free retrieval over sources/evidence.jsonl.

Staging mode may use evidence that is still pending clinical review (clearly labelled). Production mode uses
ONLY records whose review_status is "approved". English keyword overlap only: Hindi and other-language
queries will usually retrieve nothing until multilingual retrieval is built (documented limitation).
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
_STOP = {"the", "a", "an", "and", "or", "of", "to", "in", "is", "are", "for", "with", "my", "i", "it", "on", "be",
         "can", "do", "does", "what", "how", "you", "me", "have", "has", "at", "this", "that", "from", "as", "by"}


def _tokens(text: str):
    return {w for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in _STOP}


class Evidence:
    def __init__(self, allow_unreviewed: bool, path: pathlib.Path = ROOT / "sources/evidence.jsonl"):
        self.records = []
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                r = json.loads(line)
                if r["review_status"] == "approved" or allow_unreviewed:
                    self.records.append((r, _tokens(r["paraphrase"] + " " + r["section_locator"])))

    def search(self, query: str, k: int = 3):
        q = _tokens(query)
        scored = sorted(((len(q & toks), r) for r, toks in self.records), key=lambda x: -x[0])
        return [r for score, r in scored[:k] if score >= 2]
