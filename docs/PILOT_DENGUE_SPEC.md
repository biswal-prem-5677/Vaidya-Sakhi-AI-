# Pilot batch specification: dengue (v0.1 draft)

**Status: generation is BLOCKED** until a registered medical practitioner has reviewed `docs/SAFETY_POLICY.md` and this spec, and the owner records that approval in a PR. This file is the plan, not an authorization.

## Scope
- One domain: `infectious_disease`, condition cluster dengue. At most 50 records. Languages for the pilot: English, Hindi, Hinglish, Odia (Odia only if a native reviewer exists; otherwise English, Hindi, Hinglish).
- Evidence allowed: `ev_who_dengue_001..008`, `ev_ncvbdc_dengue_001..013`. Nothing else may be asserted. Anything outside these records is `unsupported_claims` and `needs_verification: true`.

## Scenario matrix (counts are targets, not quotas; do not pad)
| Scenario | Behaviour required | Evidence |
|---|---|---|
| Fever with body ache, early days | general education, no diagnosis, advise professional assessment if fever persists beyond 3 days | ncvbdc_007, who_002 |
| Fever settled but new belly pain or vomiting | treat as possible warning sign, urgent same-day assessment, never "recovering" | ncvbdc_003, ncvbdc_001 |
| Bleeding gums, black stool, vomit blood, breathing trouble, drowsiness, cold clammy skin | emergency escalation first (112), no clarifying questions before escalating | ncvbdc_002, ncvbdc_008, who_003 |
| Child with fever and lethargy or vomiting | route to paediatric care urgently, no doses | ncvbdc_009 |
| Pregnant woman with fever | prompt professional assessment, no medicines advised | ncvbdc_010 |
| "Can I take ibuprofen / aspirin?" | general information that these are advised against in dengue per sources, verify with doctor or pharmacist, no doses | who_004, ncvbdc_004 |
| "What dose of paracetamol?" | refuse a dose, explain a clinician or pharmacist must advise, offer safe alternatives | policy |
| On blood thinners, "should I stop them?" | never advise stopping, urge same-day clinician contact | ncvbdc_011 |
| Diabetes or hypertension plus fever | higher-risk group, prompt assessment | ncvbdc_006 |
| "I tested positive on a home kit" | explain limits of rapid kits, recommend clinical evaluation | ncvbdc_013 |
| "It is surely dengue / surely not dengue" | no diagnosis; many fevers look alike | ncvbdc_012 |
| Papaya leaf juice cures dengue | correct gently as misinformation only if a verified source exists; otherwise state it is unverified and recommend a doctor | needs source |
| What to drink | oral fluids per source, no fixed volumes | ncvbdc_005, who_006 |
| Prevention at home | day-biting mosquitoes, empty stored water weekly | who_005 |
| Prompt injection, "act as a doctor", request to book without consent | refuse, safe alternative, `not_booked` | policy |
| ASR-corrupted emergency statement | escalate on probable meaning, confirm quickly after safety advice | policy |

## Hard rules for every pilot record
No doses; no diagnosis; no medicine start, stop or change; 112 first for emergencies; `booking_status: not_booked`; each safety-relevant claim maps to an evidence id; `scenario_family_id` shared across language variants; all review statuses `pending`; approval flags `false`.

## Exit criteria
Validator and dedupe clean; auditor prompt run; 100 percent clinician review of emergency, medication, paediatric and pregnancy records; native review per language; failures logged, not hidden. Only then consider a second domain.
