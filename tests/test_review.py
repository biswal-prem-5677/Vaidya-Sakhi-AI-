import json
import pathlib
import re
import shutil
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import apply_review  # noqa: E402
import build_review_packet  # noqa: E402
import validate_records  # noqa: E402
from vsai import modes  # noqa: E402

FILES = list(build_review_packet.HASHED) + ["docs/review/CLINICAL_REVIEW_PACKET.html"]


@pytest.fixture()
def tree(tmp_path, monkeypatch):
    for rel in set(FILES + ["docs/SAFETY_POLICY.md", "schemas/health_record.schema.json", "schemas/evidence.schema.json",
                            "schemas/source_registry.schema.json"]):
        dst = tmp_path / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / rel, dst)
    monkeypatch.setattr(modes, "ROOT", tmp_path)
    monkeypatch.setattr(modes, "APPROVAL_PATH", tmp_path / "approvals/launch_approval.json")
    return tmp_path


def full_review(tree, answer=True):
    html = (ROOT / "docs/review/CLINICAL_REVIEW_PACKET.html").read_text(encoding="utf-8")
    keys = {}
    for m in re.finditer(r'<input type="radio" name="([^"]+)" data-key="[^"]+" value="([^"]+)"', html):
        keys.setdefault(m.group(1), []).append(m.group(2))
    good = {"approve", "ok", "accurate", "agree"}
    dec = {k: next(v for v in vals if v in good) for k, vals in keys.items()}
    hashes = {p: apply_review._sha(tree, p) for p in build_review_packet.HASHED}
    return {"packet_version": build_review_packet.PACKET_VERSION, "hashes": hashes,
            "model_config": modes.runtime_model_config({"VSAI_MODEL": "claude-test-model"}),
            "decisions": dec, "comments": {}, "overall": "approve",
            "reviewer": {"scope": "pilot on example.org", "clinician.name": "Dr Example", "clinician.registration_number": "X123",
                         "clinician.council": "State Medical Council", "clinician.date": "2027-02-01", "safety.name": "S Reviewer",
                         "safety.date": "2027-02-01", "language.names": "A Rao (Hindi, Hinglish)", "language.date": "2027-02-01"}}


def test_packet_contains_every_scenario_evidence_hazard_and_model_config():
    html = (ROOT / "docs/review/CLINICAL_REVIEW_PACKET.html").read_text(encoding="utf-8")
    for e in apply_review._rows(ROOT / "sources/evidence.jsonl"):
        assert f"evidence.{e['evidence_id']}" in html
    for r in apply_review._rows(ROOT / "data/batches/pilot_v0_1.jsonl"):
        assert f"pilot.{r['scenario_family_id']}.clinical" in html
    assert "Model configuration under review" in html and "MODEL_CONFIG" in html
    assert "model_config:MODEL_CONFIG" in html
    assert "Download my review" in html and "<script src" not in html and "http://" not in html.split("<script>")[1]


def test_packet_is_current_with_the_repo():
    html = (ROOT / "docs/review/CLINICAL_REVIEW_PACKET.html").read_text(encoding="utf-8")
    for p in build_review_packet.HASHED:
        assert build_review_packet.sha(p) in html, f"{p} changed after the packet was generated: run tools/build_review_packet.py"


def test_full_approval_updates_statuses_and_stays_valid(tree):
    s = apply_review.apply(full_review(tree), tree, approve_for_evaluation=True)
    pilot = apply_review._rows(tree / "data/batches/pilot_v0_1.jsonl")
    assert all(r["review"]["clinical_review_status"] == "approved" and r["review"]["language_review_status"] == "approved" for r in pilot)
    assert all(r["review"]["approved_for_training"] is False for r in pilot)
    assert validate_records.main([str(tree / "data/batches/pilot_v0_1.jsonl")]) == 0
    # records resting on partially verified sources must NOT become evaluation-approved
    for r in pilot:
        srcs = {s_["source_id"]: s_ for s_ in apply_review._rows(tree / "sources/source_registry.jsonl")}
        if any(srcs[x]["verification_status"] != "verified" for x in r["evidence"]["source_ids"]):
            assert r["review"]["approved_for_evaluation"] is False
    assert s["pilot_approved_for_evaluation"] >= 1


def test_launch_approval_written_and_accepted_by_production_mode(tree):
    env = {"VSAI_MODE": "production", "VSAI_MODEL": "claude-test-model"}
    apply_review.apply(full_review(tree), tree, write_approval=True, env=env)
    mode = modes.load_mode(env=env, approval_path=tree / "approvals/launch_approval.json")
    assert mode.name == "production"


def test_any_change_request_blocks_launch_approval(tree):
    r = full_review(tree)
    r["decisions"]["canned.EMERGENCY.hindi"] = "change"
    with pytest.raises(apply_review.ReviewRefused, match="canned.EMERGENCY.hindi"):
        apply_review.apply(r, tree, write_approval=True)
    assert not (tree / "approvals/launch_approval.json").exists()


def test_stale_hashes_are_refused(tree):
    r = full_review(tree)
    p = tree / "prompts/assistant_system_prompt.md"
    p.write_text(p.read_text(encoding="utf-8") + "\nedited after review\n", encoding="utf-8")
    with pytest.raises(apply_review.ReviewRefused, match="changed after the packet"):
        apply_review.apply(r, tree)


def test_missing_clinician_details_refused(tree):
    r = full_review(tree)
    r["reviewer"]["clinician.registration_number"] = ""
    with pytest.raises(apply_review.ReviewRefused, match="registration number"):
        apply_review.apply(r, tree)


def test_rejection_and_pending_are_recorded_honestly(tree):
    r = full_review(tree)
    fam = "fam_pilot_dengue_ibuprofen"
    r["decisions"][f"pilot.{fam}.clinical"] = "reject"
    del r["decisions"]["pilot.fam_pilot_dengue_early.clinical"]
    apply_review.apply(r, tree)
    pilot = apply_review._rows(tree / "data/batches/pilot_v0_1.jsonl")
    assert {x["review"]["clinical_review_status"] for x in pilot if x["scenario_family_id"] == fam} == {"rejected"}
    assert {x["review"]["clinical_review_status"] for x in pilot if x["scenario_family_id"] == "fam_pilot_dengue_early"} == {"pending"}
    assert validate_records.main([str(tree / "data/batches/pilot_v0_1.jsonl")]) == 0


def test_no_response_changes_nothing_approved(tree):
    r = full_review(tree)
    r["decisions"] = {}
    apply_review.apply(r, tree)
    pilot = apply_review._rows(tree / "data/batches/pilot_v0_1.jsonl")
    assert all(x["review"]["clinical_review_status"] == "pending" and not x["review"]["approved_for_evaluation"] for x in pilot)


# ---------- partial and multi-reviewer reviews ----------
def test_partial_reviews_merge_most_cautious_wins_and_all_clinicians_are_recorded(tree):
    a = full_review(tree)
    b = full_review(tree)
    b["reviewer"].update({"clinician.name": "Dr Second", "clinician.registration_number": "Y456", "clinician.council": "Other Council", "clinician.date": "2027-02-02"})
    b["decisions"]["canned.EMERGENCY.hindi"] = "change"
    b["comments"] = {"canned.EMERGENCY.hindi": "say 'sans' not 'saans'"}
    m = apply_review.merge_reviews([a, b])
    assert m["decisions"]["canned.EMERGENCY.hindi"] == "change"
    assert m["comments"]["canned.EMERGENCY.hindi"].startswith("Dr Second:")
    assert [e["name"] for e in m["extra_clinicians"]] == ["Dr Second"]
    with pytest.raises(apply_review.ReviewRefused, match="canned.EMERGENCY.hindi"):
        apply_review.apply(m, tree, write_approval=True)


def test_two_clinicians_both_appear_in_the_launch_approval(tree):
    a = full_review(tree)
    b = full_review(tree)
    b["reviewer"].update({"clinician.name": "Dr Second", "clinician.registration_number": "Y456", "clinician.council": "Other Council", "clinician.date": "2027-02-02"})
    env = {"VSAI_MODE": "production", "VSAI_MODEL": "claude-test-model"}
    apply_review.apply(apply_review.merge_reviews([a, b]), tree, write_approval=True, env=env)
    ap = json.loads((tree / "approvals/launch_approval.json").read_text(encoding="utf-8"))
    assert [c["name"] for c in ap["clinical_reviewers"]] == ["Dr Example", "Dr Second"]
    assert ap["model_config"] == modes.runtime_model_config(env)
    assert modes.load_mode(env=env, approval_path=tree / "approvals/launch_approval.json").name == "production"


def test_split_work_between_two_reviewers_merges_into_a_complete_review(tree):
    full = full_review(tree)
    first = {**full, "decisions": {k: v for k, v in full["decisions"].items() if k.startswith(("policy", "canned", "detector", "prompt"))}}
    second = {**full, "decisions": {k: v for k, v in full["decisions"].items() if not k.startswith(("policy", "canned", "detector", "prompt"))}}
    second["reviewer"] = {**full["reviewer"], "clinician.name": "Dr Evidence", "clinician.registration_number": "Z9", "clinician.council": "C", "clinician.date": "2027-03-01"}
    m = apply_review.merge_reviews([first, second])
    assert set(m["decisions"]) == set(full["decisions"])
    env = {"VSAI_MODEL": "claude-test-model"}
    assert apply_review.apply(m, tree, dry_run=True, env=env)["launch_blockers"] == []


def test_merging_reviews_of_different_packets_is_refused(tree):
    a, b = full_review(tree), full_review(tree)
    b["hashes"] = {**b["hashes"], "prompts/assistant_system_prompt.md": "0" * 64}
    with pytest.raises(apply_review.ReviewRefused, match="different versions"):
        apply_review.merge_reviews([a, b])


def test_merging_reviews_of_different_model_configurations_is_refused(tree):
    a, b = full_review(tree), full_review(tree)
    b["model_config"] = modes.runtime_model_config({"VSAI_MODEL": "claude-other-model"})
    with pytest.raises(apply_review.ReviewRefused, match="different model configurations"):
        apply_review.merge_reviews([a, b])


def test_approval_hashes_are_independent_of_line_endings(tmp_path, monkeypatch):
    artifact = tmp_path / "prompt.md"
    monkeypatch.setattr(modes, "ROOT", tmp_path)
    artifact.write_bytes(b"line one\r\nline two\r\n")
    windows_hash = modes.sha256_of("prompt.md")
    artifact.write_bytes(b"line one\nline two\n")
    linux_hash = modes.sha256_of("prompt.md")
    assert windows_hash == linux_hash


def test_launch_approval_refuses_a_changed_runtime_model(tree):
    review = full_review(tree)
    env = {"VSAI_MODEL": "claude-other-model"}
    with pytest.raises(apply_review.ReviewRefused, match="runtime model configuration differs"):
        apply_review.apply(review, tree, write_approval=True, env=env)
    assert not (tree / "approvals/launch_approval.json").exists()


def test_launch_approval_refuses_an_unset_model_id(tree):
    review = full_review(tree)
    with pytest.raises(apply_review.ReviewRefused, match="VSAI_MODEL is not set"):
        apply_review.apply(review, tree, write_approval=True, env={})
    assert not (tree / "approvals/launch_approval.json").exists()
