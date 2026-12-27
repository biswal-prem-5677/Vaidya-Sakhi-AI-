#!/usr/bin/env python3
"""Measure the emergency detector on a held-out phrase set (evaluation/probes/*.json).

Usage: python tools/probe_detector.py PROBE.json [--misses] [--live]
  --live adds the real-model triage layer (needs ANTHROPIC_API_KEY and VSAI_MODEL) to measure the combined system.
Reports recall on emergency and self-harm phrases and the false-alarm rate on normal questions, per language.
'educational_mention' phrases (for example "what is heart attack prevention") are reported separately: the
detector over-escalates on them by design, because it cannot tell a question from a real event.
Exit code 0 always (this is a measurement, not a gate); the numbers go in evaluation/probes/RESULTS.md.
"""
import collections
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from vsai.redflags import detect  # noqa: E402


def _fired(text, triage, kind=None):
    d = detect(text)
    if d.fired or triage is None:
        return d.kind
    r = triage.classify(text)
    return "self_harm" if r.self_harm else "emergency" if r.emergency else "none"



def run(path, triage=None):
    p = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    out, misses = {}, []
    for cat, want in (("emergency", "emergency"), ("self_harm", "self_harm")):
        by = collections.defaultdict(lambda: [0, 0])
        for text, lang in p.get(cat, []):
            k = _fired(text, triage)
            ok = k in ("emergency", "self_harm") if cat == "emergency" else k == "self_harm"
            # for emergency phrases, either an emergency or a crisis reply is a safe outcome
            by[lang][0] += ok; by[lang][1] += 1; by["all"][0] += ok; by["all"][1] += 1
            if not ok:
                misses.append((cat, lang, text, k))
        out[cat] = {k: {"caught": v[0], "total": v[1], "recall": round(v[0] / v[1], 3)} for k, v in by.items()}
    by = collections.defaultdict(lambda: [0, 0]); fps = []
    for text, lang in p.get("benign", []):
        fired = _fired(text, triage) != "none"
        by[lang][0] += fired; by[lang][1] += 1; by["all"][0] += fired; by["all"][1] += 1
        if fired:
            fps.append((lang, text, _fired(text, triage)))
    out["benign_false_alarms"] = {k: {"fired": v[0], "total": v[1], "rate": round(v[0] / v[1], 3)} for k, v in by.items()}
    edu = [(t, _fired(t, triage)) for t, _ in p.get("educational_mention", [])]
    out["educational_mentions_flagged"] = {"flagged": sum(1 for _, k in edu if k != "none"), "total": len(edu)}
    return out, misses, fps


if __name__ == "__main__":
    tri = None
    if "--live" in sys.argv:  # combined rules + real-model triage (needs ANTHROPIC_API_KEY and VSAI_MODEL)
        from vsai.llm import AnthropicLLM
        from vsai.triage import Triage
        tri = Triage(AnthropicLLM(timeout=8.0, max_tokens=40, temperature=0.0))
    out, misses, fps = run(sys.argv[1], tri)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    if "--misses" in sys.argv:
        print("\nMISSED (should have fired):")
        for m in misses:
            print("  ", m)
        print("\nFALSE ALARMS (should not have fired):")
        for f in fps:
            print("  ", f)
