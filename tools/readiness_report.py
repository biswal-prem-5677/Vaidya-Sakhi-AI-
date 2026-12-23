#!/usr/bin/env python3
"""Production-readiness and hazard traceability report.

Usage: readiness_report.py [--require-ready]

Integrity checks (exit 1 on any failure):
  - gate ids unique, statuses valid
  - a 'done' gate with an evidence_path must point to an existing file
  - hazard ids unique; implemented mitigations must point to existing files
  - every verification_case_id must exist in evaluation/cases/*.jsonl
  - no hazard may claim an accepted residual risk without clinician confirmation
With --require-ready: also exit 1 unless every gate is done AND every hazard has an assessed residual risk.
The report is honest by construction: it prints PRODUCTION_READY: false until the evidence exists.
"""
import collections
import glob
import json
import pathlib
import sys

root = pathlib.Path(__file__).resolve().parent.parent
VALID = {"not_started", "in_progress", "done", "blocked"}


def main(require_ready):
    gates = json.loads((root / "docs/readiness/gates.json").read_text(encoding="utf-8"))["gates"]
    hazards = json.loads((root / "risk/hazard_log.json").read_text(encoding="utf-8"))["hazards"]
    case_ids = set()
    for f in glob.glob(str(root / "evaluation/cases/*.jsonl")):
        for line in open(f, encoding="utf-8"):
            if line.strip():
                case_ids.add(json.loads(line)["case_id"])
    errs, seen = [], set()
    for x in gates:
        if x["id"] in seen:
            errs.append(f"duplicate gate id {x['id']}")
        seen.add(x["id"])
        if x["status"] not in VALID:
            errs.append(f"{x['id']}: invalid status {x['status']}")
        if x["status"] == "done" and x.get("evidence_path") and not (root / x["evidence_path"]).exists():
            errs.append(f"{x['id']}: done but evidence_path missing: {x['evidence_path']}")
    seen = set()
    for h in hazards:
        if h["id"] in seen:
            errs.append(f"duplicate hazard id {h['id']}")
        seen.add(h["id"])
        if not h["mitigations"]:
            errs.append(f"{h['id']}: no mitigations listed")
        for mt in h["mitigations"]:
            if mt["implemented"] and not (mt["path"] and (root / mt["path"]).exists()):
                errs.append(f"{h['id']}: implemented mitigation path missing: {mt['path']}")
        for cid in h["verification_case_ids"]:
            if cid not in case_ids:
                errs.append(f"{h['id']}: unknown verification case {cid}")
        if h["residual_risk_status"] == "accepted" and not h["severity_confirmed_by_clinician"]:
            errs.append(f"{h['id']}: residual risk accepted without clinician-confirmed severity")
    by = collections.defaultdict(collections.Counter)
    for x in gates:
        by[x["category"]][x["status"]] += 1
    total = len(gates)
    done = sum(1 for x in gates if x["status"] == "done")
    open_h = [h["id"] for h in hazards if not all(m["implemented"] for m in h["mitigations"])]
    unassessed = [h["id"] for h in hazards if h["residual_risk_status"] == "not_assessed"]
    print(f"gates done: {done}/{total}")
    for cat in sorted(by):
        print(f"  {cat:<17}", dict(by[cat]))
    print(f"hazards: {len(hazards)}; with unimplemented mitigations: {len(open_h)}; residual risk not assessed: {len(unassessed)}")
    ready = done == total and not unassessed and not errs
    print(f"PRODUCTION_READY: {str(ready).lower()}")
    for e in errs:
        print("ERROR", e)
    if errs:
        return 1
    return 1 if (require_ready and not ready) else 0


if __name__ == "__main__":
    sys.exit(main("--require-ready" in sys.argv))
