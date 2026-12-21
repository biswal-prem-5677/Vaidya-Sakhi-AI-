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
