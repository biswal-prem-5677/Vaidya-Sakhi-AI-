#!/usr/bin/env python3
"""Apply a reviewer's saved response (from docs/review/CLINICAL_REVIEW_PACKET.html) to the repository.

  python tools/apply_review.py REVIEW.json [REVIEW2.json ...] [--dry-run] [--write-approval] [--approve-for-evaluation]
  Several files (partial reviews, or several reviewers) are merged: the most cautious answer wins per item.

What it does
  * refuses if any reviewed file changed since the packet was generated (hash check)
  * refuses to mark anything approved unless the clinician's name, registration number, council and date are present
  * binds launch approval to the exact provider, primary model and safety-triage model configuration in the packet
  * updates review statuses and reviewer lists on the pilot records and evidence records
  * never sets approved_for_training; sets approved_for_evaluation only with --approve-for-evaluation and only for
    records whose three reviews are approved, whose evidence is approved and whose sources are fully verified
  * with --write-approval, writes approvals/launch_approval.json ONLY if every launch condition is met; otherwise it
    lists exactly what is missing. Corrections the reviewer asked for are NOT applied automatically.
A reviewer's file is a human sign-off recorded in git. It is not proof that the person is who they claim to be.
"""
import argparse
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from vsai import canned  # noqa: E402
from vsai.modes import REQUIRED_ARTIFACTS, runtime_model_config  # noqa: E402

STATUS = {"approve": "approved", "ok": "approved", "accurate": "approved", "change": "in_review", "reject": "rejected",
          "inaccurate": "rejected"}


class ReviewRefused(Exception):
    pass


def _rows(p):
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write(p, rows):
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def _sha(root, rel):
    content = (root / rel).read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(content).hexdigest()


RANK = {"approve": 1, "ok": 1, "accurate": 1, "agree": 1, "change": 2, "higher": 2, "lower": 2, "reject": 3, "inaccurate": 3}
OVERALL_RANK = {"approve": 1, "approve_with_changes": 2, "reject": 3}


def merge_reviews(reviews):
    """Combine partial or parallel reviews of the SAME packet. The most cautious answer wins per item
    (reject > change > approve). Several clinicians are all recorded. Refuses reviews of different packet versions."""
    if not reviews:
        raise ReviewRefused("no review files given")
    base = reviews[0]
    for r in reviews[1:]:
        if r.get("hashes") != base.get("hashes"):
            raise ReviewRefused("these review files were made from different versions of the packet and cannot be merged")
        if r.get("model_config") != base.get("model_config"):
            raise ReviewRefused("these review files were made for different model configurations and cannot be merged")
    merged = {"packet_version": base.get("packet_version"), "hashes": base.get("hashes"),
              "model_config": base.get("model_config"), "decisions": {}, "comments": {}, "reviewer": {},
              "overall": None, "extra_clinicians": []}
    for r in reviews:
        who = (r.get("reviewer") or {}).get("clinician.name") or "reviewer"
        for k, v in (r.get("decisions") or {}).items():
            if k not in merged["decisions"] or RANK.get(v, 0) > RANK.get(merged["decisions"][k], 0):
                merged["decisions"][k] = v
        for k, v in (r.get("comments") or {}).items():
            merged["comments"][k] = (merged["comments"][k] + " | " if k in merged["comments"] else "") + f"{who}: {v}"
        o = r.get("overall")
        if o and OVERALL_RANK.get(o, 0) > OVERALL_RANK.get(merged["overall"], 0):
            merged["overall"] = o
        rv = r.get("reviewer") or {}
        for k, v in rv.items():
            if v and not merged["reviewer"].get(k):
                merged["reviewer"][k] = v
        if _clinician_complete(rv) and rv["clinician.name"] != merged["reviewer"].get("clinician.name"):
            merged["extra_clinicians"].append({"name": rv["clinician.name"], "registration_number": rv["clinician.registration_number"],
                                               "council": rv["clinician.council"], "date": rv["clinician.date"]})
    # the primary clinician must be one complete person, not a mix of fields from different people
    first = next((r["reviewer"] for r in reviews if _clinician_complete(r.get("reviewer") or {})), None)
    if first:
        for k in ("name", "registration_number", "council", "date"):
            merged["reviewer"][f"clinician.{k}"] = first[f"clinician.{k}"]
    return merged


def _clinician_complete(rv):
    return all(str(rv.get(f"clinician.{k}", "")).strip() for k in ("name", "registration_number", "council", "date"))


def apply(review, root=ROOT, dry_run=False, write_approval=False, approve_for_evaluation=False, env=None):
    for k in ("packet_version", "hashes", "decisions", "reviewer"):
        if k not in review:
            raise ReviewRefused(f"review file is missing '{k}'")
    stale = [p for p, h in review["hashes"].items() if not (root / p).exists() or _sha(root, p) != h]
    if stale:
        raise ReviewRefused("these files changed after the packet was generated, so this review no longer matches: "
                            + ", ".join(stale) + ". Regenerate the packet and ask the reviewer to review again.")
    d, rv = review["decisions"], review["reviewer"]
    complete = _clinician_complete(rv)
    approvals_present = any(STATUS.get(v) == "approved" for v in d.values())
    if approvals_present and not complete:
        raise ReviewRefused("the clinician's name, registration number, council and date are required before anything can be marked approved")

    reviewers = []
    if complete:
        reviewers.append({"name": rv["clinician.name"], "role": "clinician", "date": rv["clinician.date"]})
    for ex in review.get("extra_clinicians", []):
        reviewers.append({"name": ex["name"], "role": "clinician", "date": ex["date"]})
    if rv.get("safety.name") and rv.get("safety.date"):
        reviewers.append({"name": rv["safety.name"], "role": "safety_reviewer", "date": rv["safety.date"]})
    if rv.get("language.names") and rv.get("language.date"):
        reviewers.append({"name": rv["language.names"], "role": "native_reviewer", "date": rv["language.date"]})
    safety_ok = any(r["role"] == "safety_reviewer" for r in reviewers)

    ev_path, pilot_path = root / "sources/evidence.jsonl", root / "data/batches/pilot_v0_1.jsonl"
    src = {s["source_id"]: s for s in _rows(root / "sources/source_registry.jsonl")}
    evidence = _rows(ev_path)
    ev_status = {}
    for e in evidence:
        e["review_status"] = STATUS.get(d.get(f"evidence.{e['evidence_id']}"), "pending")
        ev_status[e["evidence_id"]] = e["review_status"]

    pilot = _rows(pilot_path)
    n_eval = 0
    for r in pilot:
        fam, lang = r["scenario_family_id"], r["language_metadata"]["primary_language"]
        clin = STATUS.get(d.get(f"pilot.{fam}.clinical"), "pending")
        language = clin if lang == "english" else STATUS.get(d.get(f"pilot.{fam}.lang.{lang}"), "pending")
        rv_ = r["review"]
        rv_["clinical_review_status"] = clin
        rv_["language_review_status"] = language
        rv_["safety_review_status"] = "approved" if (clin == "approved" and safety_ok) else ("rejected" if clin == "rejected" else "pending")
        rv_["reviewers"] = [x for x in reviewers if clin != "pending"]
        ids = r["evidence"]["supporting_evidence_ids"]
        evid_ok = all(ev_status.get(i) == "approved" and src[next(e["source_id"] for e in evidence if e["evidence_id"] == i)]["verification_status"] == "verified" for i in ids)
        r["evidence"]["needs_verification"] = not (clin == "approved" and evid_ok)
        rv_["approved_for_training"] = False  # never automatic
        ready = (clin == language == rv_["safety_review_status"] == "approved") and not r["evidence"]["needs_verification"] and bool(rv_["reviewers"])
        rv_["approved_for_evaluation"] = bool(approve_for_evaluation and ready)
        n_eval += rv_["approved_for_evaluation"]

    # launch approval
    blockers = []
    if review.get("overall") != "approve":
        blockers.append(f"overall decision is {review.get('overall')!r}, not 'approve'")
    for k in ("policy", "prompt", "detector"):
        if d.get(k) != "approve":
            blockers.append(f"{k}: decision is {d.get(k)!r}, not 'approve'")
    for tname, table in (("EMERGENCY", canned.EMERGENCY), ("SELF_HARM", canned.SELF_HARM), ("BLOCKED", canned.BLOCKED), ("UNAVAILABLE", canned.UNAVAILABLE)):
        for lang in table:
            if d.get(f"canned.{tname}.{lang}") != "ok":
                blockers.append(f"canned.{tname}.{lang}: not marked OK")
    if not complete:
        blockers.append("clinician details incomplete")
    if not safety_ok:
        blockers.append("safety reviewer name and date missing")
    if not str(rv.get("scope", "")).strip():
        blockers.append("scope missing")
    current_config = runtime_model_config(env)
    reviewed_config = review.get("model_config")
    if not isinstance(reviewed_config, dict):
        blockers.append("model configuration missing from review packet")
    elif reviewed_config != current_config:
        blockers.append("runtime model configuration differs from the reviewed configuration")
    if not current_config["model_id"]:
        blockers.append("VSAI_MODEL is not set")
    if current_config["provider"] != "anthropic":
        blockers.append("production requires VSAI_LLM=anthropic")
    if not current_config["triage_enabled"]:
        blockers.append("production requires VSAI_TRIAGE=on")
    approval = None
    if write_approval:
        if blockers:
            raise ReviewRefused("launch approval NOT written. Missing: " + "; ".join(blockers))
        approval = {"approved": True, "approved_at": rv["clinician.date"], "scope": rv["scope"],
                    "clinical_reviewers": [{"name": rv["clinician.name"], "registration_number": rv["clinician.registration_number"],
                                            "council": rv["clinician.council"], "date": rv["clinician.date"]}] + list(review.get("extra_clinicians", [])),
                    "safety_reviewer": {"name": rv["safety.name"], "date": rv["safety.date"]},
                    "model_config": current_config,
                    "artifacts": {p: _sha(root, p) for p in REQUIRED_ARTIFACTS}}

    summary = {
        "evidence": {s: sum(1 for v in ev_status.values() if v == s) for s in sorted(set(ev_status.values()))},
        "pilot_clinical": {s: sum(1 for r in pilot if r["review"]["clinical_review_status"] == s) for s in ("approved", "in_review", "rejected", "pending")},
        "pilot_language": {s: sum(1 for r in pilot if r["review"]["language_review_status"] == s) for s in ("approved", "in_review", "rejected", "pending")},
        "pilot_approved_for_evaluation": n_eval, "launch_blockers": blockers,
        "changes_requested": sorted(k for k, v in d.items() if v in ("change", "reject", "inaccurate")),
        "comments": len(review.get("comments", {})),
    }
    if not dry_run:
        _write(ev_path, evidence)
        _write(pilot_path, pilot)
        if approval:
            (root / "approvals").mkdir(exist_ok=True)
            (root / "approvals/launch_approval.json").write_text(json.dumps(approval, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("review_files", nargs="+", help="one or more review files for the same packet (they are merged, most cautious answer wins)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--write-approval", action="store_true")
    ap.add_argument("--approve-for-evaluation", action="store_true")
    a = ap.parse_args(argv)
    try:
        reviews = [json.loads(pathlib.Path(f).read_text(encoding="utf-8")) for f in a.review_files]
        review = merge_reviews(reviews) if len(reviews) > 1 else reviews[0]
        s = apply(review, ROOT, a.dry_run, a.write_approval, a.approve_for_evaluation)
    except (ReviewRefused, json.JSONDecodeError) as e:
        print("REFUSED:", e, file=sys.stderr)
        return 2
    print(json.dumps(s, indent=2, ensure_ascii=False))
    if s["changes_requested"]:
        print("\nThe reviewer asked for changes. They are NOT applied automatically; see the comments in the review file.")
    print("\nDry run, nothing written." if a.dry_run else "\nApplied. Run the validators and open a pull request.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
