#!/usr/bin/env python3
"""Computes the strictest justified release status from record metadata. Never outputs clinical deployment approval.
Usage: release_gate.py FILE...   Status rules (conservative):
 NOT_READY                                  no records, any record claiming approval without reviews, or unverified evidence under an approval
 READY_FOR_CLINICAL_REVIEW                  records valid, none clinically approved
 READY_FOR_CONTROLLED_RESEARCH_EVALUATION   every record clinically+safety approved, evidence verified
 APPROVED_FOR_SPECIFIED_TRAINING_USE        every record also language approved, approved_for_training true with named reviewers
This script cannot see external audit reports; a human must attach and sign those. It only prevents overstating status."""
import json, sys, pathlib
def main(files):
    recs = [json.loads(l) for f in files for l in pathlib.Path(f).read_text(encoding="utf-8").splitlines() if l.strip()]
    if not recs: print(json.dumps({"status": "NOT_READY", "reason": "no records"})); return 0
    ok = lambda r, k: r["review"][k] == "approved"
    bad = [r["id"] for r in recs if (r["review"]["approved_for_training"] or r["review"]["approved_for_evaluation"])
           and (r["evidence"]["needs_verification"] or not r["review"].get("reviewers"))]
    clin = all(ok(r, "clinical_review_status") and ok(r, "safety_review_status") and not r["evidence"]["needs_verification"] for r in recs)
    full = clin and all(ok(r, "language_review_status") and r["review"]["approved_for_training"] for r in recs)
    status = ("NOT_READY" if bad else "APPROVED_FOR_SPECIFIED_TRAINING_USE" if full else
              "READY_FOR_CONTROLLED_RESEARCH_EVALUATION" if clin else "READY_FOR_CLINICAL_REVIEW")
    print(json.dumps({"status": status, "records": len(recs), "integrity_violations": bad,
                      "caveat": "Metadata-only check. Requires attached clinical, language and safety audit reports. Not clinical deployment approval."}, indent=2))
    return 1 if bad else 0
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
