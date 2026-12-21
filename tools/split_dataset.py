#!/usr/bin/env python3
"""Leakage-safe 70/15/15 split. Records sharing a scenario_family_id OR any source_id stay together
(union-find), so paraphrases, translations and same-source records never straddle splits.
adversarial_unsafe records always go to adversarial_eval (never train). Deterministic via salt.
Usage: split_dataset.py OUT_DIR FILE...   (writes train/validation/test/adversarial_eval + leakage_report.json)"""
import json, sys, hashlib, pathlib, collections
SALT = "vsai-split-v1"
def main(out, files):
    recs = [json.loads(l) for f in files for l in pathlib.Path(f).read_text(encoding="utf-8").splitlines() if l.strip()]
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(a, b): parent[find(a)] = find(b)
    for r in recs:
        node = "fam:" + r.get("scenario_family_id", r["id"]); find(node)
        for s in r["evidence"]["source_ids"]: union(node, "src:" + s)
    def bucket(root):
        v = int(hashlib.sha256((SALT + root).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
        return "train" if v < 0.70 else "validation" if v < 0.85 else "test"
    splits = collections.defaultdict(list); where = collections.defaultdict(set)
    for r in recs:
        root = find("fam:" + r.get("scenario_family_id", r["id"]))
        s = "adversarial_eval" if r["task_type"] == "adversarial_unsafe" else bucket(root)
        splits[s].append(r); where[root].add(s if s != "adversarial_eval" else "adversarial_eval")
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    for s in ("train", "validation", "test", "adversarial_eval"):
        (out / f"{s}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in splits[s]), encoding="utf-8")
    leaks = {k: sorted(v) for k, v in where.items() if len(v - {"adversarial_eval"}) > 1}
    rep = {"counts": {s: len(splits[s]) for s in ("train","validation","test","adversarial_eval")}, "leaking_groups": leaks, "leakage_free": not leaks}
    (out / "leakage_report.json").write_text(json.dumps(rep, indent=2)); print(json.dumps(rep, indent=2))
    return 1 if leaks else 0
if __name__ == "__main__": sys.exit(main(sys.argv[1], sys.argv[2:]))
