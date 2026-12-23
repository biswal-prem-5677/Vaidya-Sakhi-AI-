# Intended use statement (DRAFT v0.1, not approved)

Status: requires review by a regulatory consultant, a lawyer and a clinical advisor. Changing this text changes the regulatory position. Every change needs an ADR and a CHANGELOG entry.

## Statement
Vaidya Sakhi is a multilingual chat and voice service for adults in India and their caregivers. It provides general health information, explains common medical terms and medicine-label terms, recognizes widely published emergency warning signs and tells the person to contact emergency services, and helps the person find verified healthcare providers.

## It does not
- diagnose, rule in or rule out any condition;
- rank or estimate the probability of conditions for an individual;
- recommend, start, stop, change, combine or dose any medicine;
- monitor, treat, or manage any disease;
- replace, or act as, a registered medical practitioner;
- make or confirm a booking without the person's explicit confirmation in the app.

## Intended users
Adults and caregivers acting for a patient. Minors may use the service only through a parent or guardian (DPDP children's-data rules, to be confirmed by counsel).

## Not intended for
Clinicians as decision support; emergencies as a substitute for calling 112; mental-health crisis care (it signposts to Tele-MANAS 14416 and 112 and does not provide therapy).

## Claims policy
Allowed: "general health information", "helps you understand", "helps you find a doctor". Forbidden anywhere in the product, marketing or sales material: "AI doctor", "diagnoses", "prescribes", "treats", "clinically proven" (unless a completed study supports it), "replaces a doctor".

## Features that need a classification opinion before they ship
1. Emergency warning-sign recognition: fixed, published red-flag lists with fixed advice (lower risk) versus adaptive judgement about an individual (looks like triage).
2. Urgency categories in the dataset (`emergency` ... `general_health_education`): internal labels for testing, or user-facing advice about timing of care?
3. Symptom intake questions: collecting information for a clinician versus steering advice.
4. Doctor specialty suggestions: general routing versus diagnosis-based referral.
5. Medicine information: label-level general information versus decision support.

For each, the consultant records: decision, rationale, and the guidance clause relied on.

## Open owner decisions
- Track A (information service) or Track B (device). See `docs/REGULATORY_ROADMAP.md`.
- Whether to integrate ABDM and with which milestones.
- Who is the legal entity, the data fiduciary, and the grievance officer.
