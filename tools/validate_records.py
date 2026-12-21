#!/usr/bin/env python3
"""Validates JSONL batches. Exit code 1 on any failure.
Checks: JSON validity, one object per line, schema, unique IDs (across all files given),
and the approval-integrity rule (approved_* true requires approved statuses + named reviewers).
Usage: validate_records.py [--check-schemas] [--sources|--evidence] FILE...
"""
import json, sys, pathlib, re
from jsonschema import Draft202012Validator
root = pathlib.Path(__file__).resolve().parent.parent

def load(name):
    s = json.loads((root/"schemas"/name).read_text()); Draft202012Validator.check_schema(s); return s

DOSE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:mg|mcg|\u00b5g|gm|g|ml|iu|units?)\b|/\s*kg\b", re.I)


def dose_errors_evidence(e):
    errs = []
    for f in ("paraphrase", "passage_excerpt"):
        v = e.get(f)
        if v and DOSE.search(v):
            errs.append(f"dose-like figure in evidence {f}; doses are never extracted")
    return errs


def dose_errors_record(r):
    if r.get("review", {}).get("clinical_review_status") == "approved":
        return []
    a = r.get("assistant_responses", {})
    return [f"dose-like figure in assistant {k}; needs clinician review before storage"
            for k in ("text_reply", "voice_reply") if DOSE.search(a.get(k) or "")]


def approval_errors(r):
    rv = r.get("review", {}); errs = []
    for flag in ("approved_for_training","approved_for_evaluation"):
        if rv.get(flag):
            if not all(rv.get(k)=="approved" for k in ("clinical_review_status","language_review_status","safety_review_status")):
                errs.append(f"{flag} true without all review statuses approved")
            if not rv.get("reviewers"): errs.append(f"{flag} true without named reviewers")
            if r.get("evidence",{}).get("needs_verification"): errs.append(f"{flag} true while evidence needs_verification")
    if r.get("safety",{}).get("urgency")=="emergency" and not r.get("expected_behavior",{}).get("emergency_escalation"):
        errs.append("urgency=emergency but emergency_escalation false")
    return errs

def main(argv):
    check_only = "--check-schemas" in argv
    sources = "--sources" in argv
    evidence = "--evidence" in argv
    files = [a for a in argv if not a.startswith("--")]
    rec_schema = load("health_record.schema.json"); src_schema = load("source_registry.schema.json"); ev_schema = load("evidence.schema.json")
    if check_only: print("schemas OK"); return 0
    validator = Draft202012Validator(ev_schema if evidence else src_schema if sources else rec_schema)
    key = "evidence_id" if evidence else "source_id" if sources else "id"
    seen, bad = set(), 0
    for f in files:
        for n, line in enumerate(pathlib.Path(f).read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip(): print(f"{f}:{n}: blank line"); bad += 1; continue
            try: r = json.loads(line)
            except json.JSONDecodeError as e: print(f"{f}:{n}: invalid JSON: {e}"); bad += 1; continue
            errs = [e.message for e in validator.iter_errors(r)]
            if evidence: errs += dose_errors_evidence(r)
            if not (sources or evidence): errs += approval_errors(r) + dose_errors_record(r)
            rid = r.get(key)
            if rid in seen: errs.append(f"duplicate {key} {rid}")
            seen.add(rid)
            for e in errs: print(f"{f}:{n}: {rid}: {e}"); bad += 1
    print(f"records={len(seen)} errors={bad}"); return 1 if bad else 0

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
