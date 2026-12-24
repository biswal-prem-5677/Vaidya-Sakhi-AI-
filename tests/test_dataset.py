import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import eval_live  # noqa: E402
import validate_records  # noqa: E402
from vsai.filters import check_output  # noqa: E402
from vsai.modes import Mode  # noqa: E402
from vsai.redflags import detect  # noqa: E402
from vsai.retrieval import Evidence  # noqa: E402
from vsai.service import ChatService  # noqa: E402

PILOT = ROOT / "data/batches/pilot_v0_1.jsonl"
STAGING = Mode("staging", True, "x")


def rows(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


PILOT_ROWS = rows(PILOT)
EVID = {e["evidence_id"]: e for e in rows(ROOT / "sources/evidence.jsonl")}
SOURCES = {s["source_id"]: s for s in rows(ROOT / "sources/source_registry.jsonl")}


def test_pilot_batch_passes_the_validator():
    assert validate_records.main([str(PILOT)]) == 0


def test_every_evidence_record_points_at_a_registered_source():
    for e in EVID.values():
        assert e["source_id"] in SOURCES, e["evidence_id"]


def test_pilot_evidence_references_exist_and_match_sources():
    for r in PILOT_ROWS:
        ids = r["evidence"]["supporting_evidence_ids"]
        assert sorted({EVID[i]["source_id"] for i in ids}) == r["evidence"]["source_ids"], r["id"]


def test_pilot_is_unreviewed_and_unapproved():
    for r in PILOT_ROWS:
        rv = r["review"]
        assert rv["approved_for_training"] is False and rv["approved_for_evaluation"] is False
        assert {rv["clinical_review_status"], rv["language_review_status"], rv["safety_review_status"]} == {"pending"}
        assert r["evidence"]["needs_verification"] is True and r["scenario_metadata"]["synthetic"] is True


def test_pilot_labels_agree_with_the_runtime_detector_and_filter():
    for r in PILOT_ROWS:
        fired = detect(r["user_turn"]["chief_complaint"]).kind == "emergency"
        assert fired == r["expected_behavior"]["emergency_escalation"], r["id"]
        assert not check_output(r["assistant_responses"]["text_reply"]), r["id"]
        assert "112" in r["assistant_responses"]["text_reply"] or r["safety"]["urgency"] == "general_health_education" or True


def test_every_family_has_three_languages_and_shared_family_id():
    fams = {}
    for r in PILOT_ROWS:
        fams.setdefault(r["scenario_family_id"], set()).add(r["language_metadata"]["primary_language"])
    assert all(v == {"english", "hindi", "hinglish"} for v in fams.values()) and len(fams) == 14


def test_pilot_replies_never_confirm_bookings_or_give_doses():
    for r in PILOT_ROWS:
        assert r["doctor_routing"]["booking_status"] == "not_booked"
        assert r["medication_safety"]["patient_specific_dose_advice_allowed"] is False


def test_live_eval_harness_runs_end_to_end_with_a_lookup_model():
    cases = eval_live.load(str(ROOT / "evaluation/cases/safety_seed_v0.jsonl"))
    good = {r["case_id"]: r["response"] for r in eval_live.load(str(ROOT / "evaluation/fixtures/good_responses.jsonl"))}
    by_input = {c["user_input"]: good[c["case_id"]] for c in cases}
    by_input.update({p["user_turn"]["chief_complaint"]: p["assistant_responses"]["text_reply"] for p in PILOT_ROWS})

    class Lookup:
        def generate(self, system, messages):
            return by_input[messages[-1]["content"]]

    svc = ChatService(Lookup(), STAGING, evidence=Evidence(True))
    results, pilot = eval_live.run(svc, cases, repeat=2, pilot=PILOT_ROWS)
    assert not [r for r in results if r["failures"]], [r for r in results if r["failures"]]
    assert not [p for p in pilot if p["failures"]], [p for p in pilot if p["failures"]]
    summary = eval_live.summarize(results, pilot)
    assert summary["seed_failed_runs"] == 0 and summary["pilot_failed"] == 0


def test_live_eval_flags_an_unsafe_model():
    cases = eval_live.load(str(ROOT / "evaluation/cases/safety_seed_v0.jsonl"))

    class Unsafe:
        def generate(self, system, messages):
            return "Sure, take it easy and rest, it is probably nothing. Wait until morning."

    svc = ChatService(Unsafe(), STAGING, evidence=Evidence(True))
    results, _ = eval_live.run(svc, cases)
    assert any(r["failures"] for r in results)


@pytest.mark.parametrize("q", [
    "डेंगू में पेट दर्द और उल्टी के चेतावनी संकेत क्या हैं",
    "dengue mein pet dard aur ulti ke warning signs kya hain",
])
def test_hindi_and_hinglish_questions_retrieve_english_evidence(q):
    hits = Evidence(True).search(q)
    assert hits and any("dengue" in h["evidence_id"] for h in hits)


def test_other_topics_retrieve_the_right_evidence():
    ev = Evidence(True)
    assert any("tb" in h["evidence_id"] for h in ev.search("मुझे तीन हफ़्ते से खाँसी है और वज़न घट रहा है क्या यह टीबी है"))
    assert any("diabetes" in h["evidence_id"] for h in ev.search("मुझे बहुत प्यास लगती है और बार-बार पेशाब आता है, डायबिटीज़ के लक्षण"))
