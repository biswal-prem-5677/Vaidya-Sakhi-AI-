#!/usr/bin/env python3
"""Coverage matrix: evidence records per source specialty and verification status, plus taxonomy domains with zero coverage.
Usage: coverage.py > sources/reports/coverage_matrix.json"""
import json, pathlib, collections
root = pathlib.Path(__file__).resolve().parent.parent
rd = lambda p: [json.loads(l) for l in (root/p).read_text(encoding="utf-8").splitlines() if l.strip()]
src = {s["source_id"]: s for s in rd("sources/source_registry.jsonl")}
ev = rd("sources/evidence.jsonl"); tx = json.loads((root/"taxonomy/taxonomy.json").read_text())
cnt = collections.defaultdict(lambda: collections.Counter())
for e in ev:
    s = src.get(e["source_id"])
    if not s: raise SystemExit(f"evidence {e['evidence_id']} references unknown source {e['source_id']}")
    cnt[s["specialty"]][s["verification_status"]] += 1
domains = {d: dict(cnt.get(d, {})) for d in tx["medical_domains"]}
other = {k: dict(v) for k, v in cnt.items() if k not in tx["medical_domains"]}
zero = [d for d, v in domains.items() if not v]
print(json.dumps({"evidence_by_domain": domains, "evidence_in_non_taxonomy_specialties": other, "domains_with_zero_coverage": zero,
  "note": "Counts evidence records, not clinical completeness. Specialty labels are free text and mapped by exact match only."}, indent=2))
