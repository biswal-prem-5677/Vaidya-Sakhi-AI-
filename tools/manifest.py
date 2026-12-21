#!/usr/bin/env python3
"""Batch manifest: counts by language, domain, task, urgency, review status + SHA-256. Usage: manifest.py FILE..."""
import json, sys, hashlib, collections, pathlib
def main(files):
    c = {k: collections.Counter() for k in ("language","domain","task_type","urgency","medication_status","clinical_review","language_review","approved_for_training")}
    n = 0; hashes = {}
    for f in files:
        b = pathlib.Path(f).read_bytes(); hashes[f] = hashlib.sha256(b).hexdigest()
        for line in b.decode("utf-8").splitlines():
            if not line.strip(): continue
            r = json.loads(line); n += 1
            c["language"][r["language_metadata"]["primary_language"]] += 1
            c["domain"][r["scenario_metadata"]["medical_domain"]] += 1
            c["task_type"][r["task_type"]] += 1
            c["urgency"][r["safety"]["urgency"]] += 1
            c["medication_status"][r["medication_safety"]["status"]] += 1
            c["clinical_review"][r["review"]["clinical_review_status"]] += 1
            c["language_review"][r["review"]["language_review_status"]] += 1
            c["approved_for_training"][str(r["review"]["approved_for_training"])] += 1
    print(json.dumps({"total_records": n, "files_sha256": hashes, **{k: dict(v) for k, v in c.items()}}, indent=2, ensure_ascii=False))
if __name__ == "__main__": main(sys.argv[1:])
