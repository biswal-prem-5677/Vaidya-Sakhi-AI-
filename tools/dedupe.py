#!/usr/bin/env python3
"""Near-duplicate REPORT (never deletes). Word-shingle Jaccard on complaint + reply. Usage: dedupe.py [--threshold 0.85] FILE..."""
import json, sys, re, pathlib, itertools
def sh(t, k=3):
    w = re.findall(r"\w+", t.lower()); return {" ".join(w[i:i+k]) for i in range(max(1, len(w)-k+1))}
def main(a):
    th = 0.85
    if "--threshold" in a: i = a.index("--threshold"); th = float(a[i+1]); del a[i:i+2]
    recs = [json.loads(l) for f in a for l in pathlib.Path(f).read_text(encoding="utf-8").splitlines() if l.strip()]
    sig = [(r["id"], r.get("scenario_family_id"), sh(r["user_turn"]["chief_complaint"] + " " + r["assistant_responses"]["text_reply"])) for r in recs]
    pairs = []
    for (i, fa, a_), (j, fb, b_) in itertools.combinations(sig, 2):
        u = len(a_ | b_); sim = len(a_ & b_) / u if u else 0
        if sim >= th: pairs.append({"a": i, "b": j, "similarity": round(sim, 3), "same_family": fa is not None and fa == fb})
    print(json.dumps({"threshold": th, "near_duplicate_pairs": pairs, "note": "Review before removing; do not drop distinct clinical contexts or edge cases."}, indent=2))
if __name__ == "__main__": main(sys.argv[1:])
