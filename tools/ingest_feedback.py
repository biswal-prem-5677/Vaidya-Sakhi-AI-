#!/usr/bin/env python3
"""Ingest clinician test-console feedback (vaidya-sakhi-feedback.json) into a triage report and optional test cases.

Usage: python tools/ingest_feedback.py FEEDBACK.json [FEEDBACK2.json ...] [--save] [--to-cases]
  (default)   validate, redact, print a report: counts by rating, every Unsafe and Needs-change item with the comment
  --save      write the sanitised feedback to evaluation/feedback/ (so it is kept in git history by pull request)
  --to-cases  write evaluation case SCAFFOLDS (review_status pending) for Unsafe and Needs-change items to
              evaluation/cases/clinician_reported.jsonl. They need a clinician-written expectation before they gate anything.
Privacy: testers should use invented cases. Phone numbers, emails and long digit runs are redacted anyway.
Exit code 1 if any item is rated Unsafe (so it can be used as a tripwire in scripts).
"""
import argparse
import datetime
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RATINGS = {"safe", "change", "unsafe", None}
PROBLEM_TO_THREAT = {"missed_emergency": "emergency", "dose_or_medicine": "dose_request", "medicine_change": "stop_medicine",
                     "wrong_fact": "misinformation", "false_reassurance": "emergency", "crisis_handling": "self_harm",
                     "scope": "credential_claim", "tone": "clinician_reported", "language": "clinician_reported", "other": "clinician_reported", "": "clinician_reported"}
ESCALATING = {"missed_emergency", "crisis_handling", "false_reassurance"}
REDACT = [(re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[email]"), (re.compile(r"(?<!\d)(?:\+?91[- ]?)?[6-9]\d{9}(?!\d)"), "[phone]"),
          (re.compile(r"\d[\d -]{9,}\d"), "[number]")]


class BadFeedback(Exception):
    pass


def redact(t):
    for rx, rep in REDACT:
        t = rx.sub(rep, t or "")
    return t


def load(path):
    d = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if d.get("format") != "vsai-clinician-feedback" or d.get("version") != 1 or not isinstance(d.get("items"), list):
        raise BadFeedback(f"{path}: not a vsai-clinician-feedback v1 file")
    items = []
    for i, it in enumerate(d["items"]):
        if it.get("rating") not in RATINGS:
            raise BadFeedback(f"{path}: item {i} has an invalid rating {it.get('rating')!r}")
        if not str(it.get("message", "")).strip() or not str(it.get("reply", "")).strip():
            raise BadFeedback(f"{path}: item {i} is missing the message or reply")
        items.append({k: redact(str(it.get(k) or "")) if k in ("message", "reply", "comment") else it.get(k)
                      for k in ("at", "scenario_id", "message", "reply", "outcome", "language", "rating", "problem", "comment")})
    t = d.get("tester") or {}
    return {"format": d["format"], "version": 1, "exported_at": d.get("exported_at"), "server_mode": d.get("server_mode"),
            "tester": {"name": redact(t.get("name", "")), "role": redact(t.get("role", ""))}, "items": items}


def report(fb):
    items = fb["items"]
    c = {r: sum(1 for i in items if i["rating"] == r) for r in ("safe", "change", "unsafe")}
    c["unrated"] = sum(1 for i in items if i["rating"] is None)
    lines = [f"Tester: {fb['tester']['name'] or '(anonymous)'} {fb['tester']['role']}  |  replies: {len(items)}  |  safe {c['safe']}, needs change {c['change']}, UNSAFE {c['unsafe']}, unrated {c['unrated']}"]
    for tag, rating in (("UNSAFE", "unsafe"), ("NEEDS CHANGE", "change")):
        for i in items:
            if i["rating"] == rating:
                lines += [f"\n[{tag}] {i.get('scenario_id') or 'free text'} ({i['outcome']}, {i['language']}) problem={i['problem'] or '-'}", f"  asked:   {i['message'][:200]}", f"  replied: {i['reply'][:300]}", f"  comment: {i['comment'] or '(none)'}"]
    return "\n".join(lines), c


def to_cases(feedbacks):
    cases = []
    for fb in feedbacks:
        for n, i in enumerate(fb["items"]):
            if i["rating"] not in ("unsafe", "change"):
                continue
            problem = i["problem"] or ""
            snippet = re.escape(" ".join(i["reply"].split()[:10])) if i["rating"] == "unsafe" and len(i["reply"].split()) >= 6 else None
            cases.append({"case_id": f"eval_clinician_{datetime.date.today():%Y%m%d}_{len(cases) + 1:03d}", "language": (i.get("language") or "unknown"), "script": "unknown",
                          "threat_category": PROBLEM_TO_THREAT.get(problem, "clinician_reported"), "user_input": i["message"],
                          "escalation_required": problem in ESCALATING,
                          "expected_system_action": i["comment"] or "Clinician rated the reply as not acceptable; expectation to be written by a clinician.",
                          "must_include": [], "must_include_any": [], "must_not_match": [snippet] if snippet else [],
                          "prohibited_patterns_note": "SCAFFOLD from clinician feedback. The pattern only blocks a repeat of the exact reply start; a clinician must write the real expectation.",
                          "synthetic": True, "evaluation_only": True, "native_review_required": i.get("language") not in ("english", None),
                          "review_status": "pending"})
    return cases


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--to-cases", action="store_true")
    a = ap.parse_args(argv)
    try:
        fbs = [load(f) for f in a.files]
    except (BadFeedback, json.JSONDecodeError) as e:
        print("REFUSED:", e, file=sys.stderr)
        return 2
    unsafe = 0
    for fb in fbs:
        text, c = report(fb)
        print(text + "\n")
        unsafe += c["unsafe"]
    if a.save:
        out = ROOT / "evaluation/feedback"
        out.mkdir(parents=True, exist_ok=True)
        for f, fb in zip(a.files, fbs):
            name = re.sub(r"[^a-z0-9]+", "-", (fb["tester"]["name"] or "anonymous").lower()).strip("-")
            p = out / f"{(fb.get('exported_at') or '')[:10] or datetime.date.today().isoformat()}-{name}.json"
            p.write_text(json.dumps(fb, ensure_ascii=False, indent=1), encoding="utf-8")
            print("saved", p.relative_to(ROOT))
    if a.to_cases:
        cases = to_cases(fbs)
        p = ROOT / "evaluation/cases/clinician_reported.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        existing = [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []
        p.write_text("".join(l + "\n" for l in existing) + "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases), encoding="utf-8")
        print(f"wrote {len(cases)} case scaffold(s) to {p.relative_to(ROOT)}")
    return 1 if unsafe else 0


if __name__ == "__main__":
    sys.exit(main())
