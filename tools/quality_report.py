#!/usr/bin/env python3
"""Readability and length metrics for assistant text (fixed messages and sample replies).

Usage: python tools/quality_report.py [--flag]
Measures what can be measured without users: words per reply, words per sentence, the longest sentence, and for
English the Flesch Reading Ease (higher is easier; about 60+ is plain English). Flags replies that are long for a
phone screen (more than 110 words) or contain sentences too long to read aloud comfortably (more than 25 words).
This does NOT measure whether answers are correct or helpful: only people and clinicians can judge that.
"""
import json
import pathlib
import re
import statistics
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from vsai import canned  # noqa: E402

SPLIT = re.compile(r"(?<=[.!?।])\s+")
MAX_WORDS, MAX_SENT = 110, 25


def words(t):
    return re.findall(r"[\w'’\u0900-\u097F]+", t)


def syllables(w):
    w = w.lower()
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups) - (1 if w.endswith("e") and len(groups) > 1 else 0)
    return max(1, n)


def metrics(text, english):
    sents = [s for s in SPLIT.split(text.strip()) if s.strip()]
    ws = words(text)
    per = [len(words(s)) for s in sents]
    m = {"words": len(ws), "sentences": len(sents), "avg_sentence_words": round(sum(per) / max(1, len(per)), 1), "longest_sentence_words": max(per) if per else 0}
    if english and ws:
        syl = sum(syllables(w) for w in ws)
        m["flesch_reading_ease"] = round(206.835 - 1.015 * (len(ws) / max(1, len(sents))) - 84.6 * (syl / len(ws)), 1)
    m["flags"] = (["long for a phone screen"] if len(ws) > MAX_WORDS else []) + (["has a sentence too long to read aloud"] if m["longest_sentence_words"] > MAX_SENT else [])
    return m


def main(flag_only=False):
    rows = []
    for tname, table in (("EMERGENCY", canned.EMERGENCY), ("SELF_HARM", canned.SELF_HARM), ("BLOCKED", canned.BLOCKED), ("UNAVAILABLE", canned.UNAVAILABLE)):
        for lang, text in table.items():
            rows.append((f"fixed.{tname}.{lang}", lang, metrics(text, lang == "english")))
    for line in (ROOT / "data/batches/pilot_v0_1.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        lang = r["language_metadata"]["primary_language"]
        rows.append((f"pilot.{r['id']}.{r['scenario_family_id'].replace('fam_pilot_', '')}.{lang}", lang, metrics(r["assistant_responses"]["text_reply"], lang == "english")))
    flagged = [r for r in rows if r[2]["flags"]]
    for name, lang, m in (flagged if flag_only else rows):
        print(f"{name:70} words={m['words']:3} longest_sentence={m['longest_sentence_words']:2} " + (f"flesch={m['flesch_reading_ease']:5} " if 'flesch_reading_ease' in m else "") + " ".join(m["flags"]))
    summary = {}
    for lang in ("english", "hindi", "hinglish"):
        ms = [m for _, l, m in rows if l == lang]
        summary[lang] = {"replies": len(ms), "median_words": statistics.median(m["words"] for m in ms),
                         "max_words": max(m["words"] for m in ms), "max_sentence_words": max(m["longest_sentence_words"] for m in ms),
                         "flagged": sum(1 for m in ms if m["flags"])}
        fl = [m["flesch_reading_ease"] for m in ms if "flesch_reading_ease" in m]
        if fl:
            summary[lang]["median_flesch"] = statistics.median(fl)
    print(json.dumps(summary, indent=1))
    return summary


if __name__ == "__main__":
    main("--flag" in sys.argv)
