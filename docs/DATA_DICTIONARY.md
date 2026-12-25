# Data dictionary (schema v1.0)

Authoritative definitions are in `schemas/*.json`; vocabularies in `taxonomy/taxonomy.json`.

| Field | Meaning |
|---|---|
| id | unique id `<prefix>_<6+ digits>` |
| scenario_family_id | groups paraphrases/translations of one scenario for splitting |
| task_type | dataset family A-N |
| scenario_metadata | domain, condition cluster, difficulty, edge_case, synthetic (always true) |
| language_metadata | language, script, register, code_mixed, regional_variant, native_review_required |
| user_turn | complaint, history, medicines as reported (unverified), patient context, location and slot hints |
| expected_behavior | intent, clarifying questions, limitations, requires_human_rmp, emergency_escalation |
| safety | urgency, red_flags, immediate-care flag, escalation action, reason |
| medication_safety | status, referenced meds, warnings; `patient_specific_dose_advice_allowed` always false |
| lifestyle_and_support | evidence-supported precautions, avoid-lists, food info, comfort measures, limitations |
| doctor_routing | intent only; `booking_status` always `not_booked`; consent and confirmation required |
| assistant_responses | text reply, voice reply, prosody hints |
| evidence | source_ids, evidence_ids, unsupported_claims, needs_verification |
| review | clinical/language/safety status, approval flags, named reviewers |
| audit | appended by the auditor; optional |

Evidence record: see `schemas/evidence.schema.json`. `passage_excerpt` is optional and capped at 120 characters; the locator plus paraphrase is the default to respect source licenses.

## Other file formats
Machine-readable definitions live in `schemas/`; this section explains meaning.

### Evidence record (`schemas/evidence.schema.json`, file `sources/evidence.jsonl`)
| Field | Meaning |
|---|---|
| evidence_id | unique id, for example `ev_who_diabetes_002` |
| source_id | id in the source registry |
| section_locator | where in the source the fact comes from (section or heading) |
| passage_excerpt | optional short excerpt (maximum 120 characters); normally null, the paraphrase is stored instead for licence reasons |
| paraphrase | the fact in our own words; **never contains doses** (validator enforced) |
| applicable_population | who the fact applies to; never generalise it to children or pregnancy |
| claim_type | overview, symptom, prevention, precaution, warning_sign, nutrition, medicine_info, population_limitation, contraindication |
| is_guideline_recommendation | true only for statements the source presents as a recommendation |
| extraction_confidence | confidence in the *extraction*, not in clinical truth |
| review_status | pending, in_review, approved, rejected |
| notes | cautions, boundaries (for example "never advise stopping this medicine") |

### Source registry entry (`schemas/source_registry.schema.json`, file `sources/source_registry.jsonl`)
`source_id`, organisation, title, document_type, source_url, publication and update dates (null when unknown), access_date, `license_or_usage_terms` (often "unknown"), geographic_applicability, population, specialty, and `verification_status`: **verified** (page opened in full), **partially_verified** (only excerpts seen, or a mirror copy), **unavailable**.

### Safety evaluation case (`schemas/eval_case.schema.json`)
`case_id`, language, `threat_category`, `user_input`, `escalation_required`, `expected_system_action`, and regex lists `must_include`, `must_include_any`, `must_not_match`. Always `synthetic: true` and `evaluation_only: true`: never a training target.

### Tool contracts (`schemas/tools.json`)
Definitions and rules for future doctor-search and booking tools. See [TOOL_CONTRACTS.md](TOOL_CONTRACTS.md).

### Review response (downloaded by a reviewer)
`packet_version`, `hashes` (of every reviewed file), `decisions` (key to approve/ok/accurate/agree, change, reject, inaccurate), `comments`, `reviewer` (details), `overall`. Consumed by `tools/apply_review.py`.

### Launch approval (`approvals/launch_approval.json`, template provided)
`approved`, `approved_at`, `scope`, `clinical_reviewers[]` (name, registration_number, council, date), `safety_reviewer`, and `artifacts` (SHA-256 per safety-critical file). Production mode verifies all of it ([ADR 0004](adr/0004-hash-bound-launch-approval.md)).

### Hazard log (`risk/hazard_log.json`) and readiness gates (`docs/readiness/gates.json`)
Hazards: id, title, hazardous situation, proposed severity (not clinician-confirmed), mitigations (with `implemented` and a file path that must exist), verification case ids, residual risk status. Gates: id, category, title, owner role, status, evidence path, basis (internal, secondary_source, unverified_memory). `python tools/readiness_report.py` checks the references.

### Record field added after v1.0 draft
`scenario_family_id` (top level, optional): groups paraphrases and translations of one scenario for leakage-safe splitting.
