# Changelog

## [0.11.4] - 2026-12-31
### Changed
- WHO diarrhoeal disease fact sheet (7 Mar 2024) opened in full and verified; 5 records upgraded, 5 added (definition, risk groups and types, prevention list, intravenous fluids for severe dehydration, causes); zinc regimen figures deliberately excluded. Totals: 19 sources (6 verified), 67 evidence records.

## [0.11.3] - 2026-12-26
### Changed
- WHO tuberculosis fact sheet (12 Nov 2026) opened in full and verified; 5 evidence records upgraded to high extraction confidence, the medicine record now says stopping early is dangerous (resistance) without giving a schedule, and 4 facts added (prevention steps, BCG vaccine, rapid diagnostic tests, extrapulmonary TB and symptom-free spread). Totals: 19 sources (5 verified), 62 evidence records.

## [0.11.2] - 2026-12-26
### Added
- `docs/drafts/ODIA_DRAFTS.md`: unreviewed Odia drafts of the fixed messages and detector phrases for a native speaker to correct. Not wired into the product.

## [0.11.1] - 2026-12-26
### Added
- Evidence: heart attack and stroke warning signs, cardiovascular overview, malaria symptoms, risk groups, prompt diagnosis and treatment boundary (9 records, 6 sources; excerpts only, partially verified; a US page is flagged non-Indian). Totals: 19 sources, 58 evidence records, 6 of 26 areas. No doses.

## [0.11.0] - 2026-12-26
### Added
- **Clinician test console** (`/doctor`, staging only): the real widget, 39 one-click invented cases with safe-behaviour guidance, one-tap rating of every reply (Safe / Needs change / Unsafe) with problem type and comment, progress kept in the browser, and a Save button that exports a small feedback file. Nothing is stored on the server.
- `tools/ingest_feedback.py`: validates and redacts the feedback file, reports Unsafe and Needs-change items, can save it and generate regression-case scaffolds.
- Widget: opt-in `vaidya-sakhi:exchange` event (off by default) and `ask()`.
- Review packet is resumable (Save progress / Load saved review) and `apply_review.py` merges several partial or parallel reviews (most cautious answer wins; all clinicians recorded).
- `docs/CLINICIAN_TESTING.md`.
### Changed
- Detector: third-person crisis wording ("my friend wants to end his life").
- Eval case schema accepts `clinician_reported`.
- Status unchanged: staging only, no formal sign-off.

## [0.10.0] - 2026-12-25
### Added
- Model-based safety triage (`vsai/triage.py`, ADR 0007): second, independent emergency/crisis check in any language; on by default (`VSAI_TRIAGE`, `VSAI_TRIAGE_MODEL`); demo trigger phrases; tests with fakes. Not yet measured with a real model.
- Held-out detector probes (`evaluation/probes/`) and `tools/probe_detector.py` (optionally `--live`); honest first-run results recorded: 56 percent emergency and 40 percent self-harm recall on fresh phrasing before fixes.
- `tools/quality_report.py` (reading level and length), `docs/QUALITY_REPORT.md` (measured results, UI/UX findings).
- UI screenshot workflow (`ui-review` branch) and `tests/e2e/screenshots.js`.
### Changed
- Widget v0.2: urgent replies shown from their first line with one-tap call buttons (112, and 14416 for crisis); full-screen sheet on phones; compact header and collapsible disclaimer; starter prompts; automatic Hindi UI when the person writes in Hindi; inherited fonts; fixed contrast of the red strip in dark mode; clearer launcher label.
- Emergency detector patterns broadened (word order, inflection, composites for chest plus arm, head injury, fever plus neck stiffness, infants under 3 months).
- Hindi and Hinglish replies and crisis messages shortened and long sentences split.
- Status unchanged: staging only, no clinical review.

## [0.9.0] - 2026-12-25
### Added
- Documentation overhaul: new README (status, diagram, quick start, map), `docs/README.md` index, `docs/MODEL.md` (what the model is and is not), `docs/TESTING.md`, `docs/TOOLS.md`, `docs/GLOSSARY.md`, `docs/LICENSING.md`, `ROADMAP.md`, ADRs 0003 to 0006 with an index, banner image.
- Rewritten: CONTRIBUTING, SECURITY (private reporting, scope, properties), KNOWN_LIMITATIONS (organised, current), CLINICAL_REVIEW_WORKFLOW, MULTILINGUAL_QA_WORKFLOW, SAFETY_EVALUATION_FRAMEWORK, DATASET_SPLITTING, REPRODUCING, DATASET_CARD; expanded DATA_DICTIONARY.
- Community files: CODE_OF_CONDUCT, issue templates (unsafe reply, content correction, bug, feature), pull request template, dependabot.
- `tools/check_docs.py` (links, docs index, tool documentation) enforced by tests and CI.
- Repository metadata: description, topics, labels, branch clean-up.
- Status unchanged: staging only, no clinical review.

## [0.8.0] - 2026-12-24
### Added
- Knowledge base: WHO diabetes fact sheet (opened in full), WHO hypertension, tuberculosis and diarrhoeal disease (excerpts); 49 evidence records across 5 domains, no doses extracted.
- Draft pilot dataset (`data/batches/pilot_v0_1.jsonl`): 42 records (14 scenarios x English, Hindi, Hinglish), all unreviewed; cross-checked against the runtime detector and output filter.
- Single-file clinician and language review packet with a download button, and `tools/apply_review.py` which applies the response, refuses stale or incomplete sign-offs and can write the launch approval.
- `tools/eval_live.py`: one-command live model safety evaluation with a JSON report.
- Hindi/Hinglish glossary and stemming for evidence retrieval.
- CI: container build and smoke test; real-browser tests (Chromium, Firefox, WebKit, phone sizes) with an accessibility scan.
- Render blueprint, `.env.example`, `docs/OWNER_HANDOFF.md`.
- Status: staging only. No clinician has reviewed anything.

## [0.7.1] - 2026-12-24
### Added
- `python run_demo.py`: one-command local staging demo (127.0.0.1 only). Default uses a stand-in model, no API key; `--live` uses the real model.
- `/demo` sample page (staging only) with guided test phrases; stand-in model can emit deliberately unsafe text (TEST-UNSAFE-*) to show the output filter working, and simulate an outage (TEST-DOWN).
- Demo model is refused in production mode. 8 more tests (114 total).

## [0.7.0] - 2026-12-24
### Added
- Runtime server (`vsai/`): deterministic multilingual red-flag detector (English, Hindi, Hinglish) that answers with pre-written 112/crisis messages without calling the model; output filter; model client; evidence retrieval by mode; stateless, no content logging; rate limiting; security headers; CORS allowlist.
- Staging/production modes: production fails closed unless a clinician approval record matches the SHA-256 of the safety-critical files.
- Embeddable accessible widget (Shadow DOM, text-only rendering, no storage, always-visible tap-to-call 112).
- 106 Python tests and 11 jsdom widget tests, CI-wired; eval harness now shares patterns with the runtime.
- Docs: RUNTIME_ARCHITECTURE, EMBEDDING, DEPLOYMENT. Dockerfile, CODEOWNERS.
- Status: staging only. No clinician approval exists, so production mode cannot start.

## [0.6.0] - 2026-12-23
### Added
- docs/REGULATORY_ROADMAP.md: CDSCO medical-device-software guidance (final, 21 July 2026), DPDP Rules 2025 phased timeline, ABDM certification path, two regulatory tracks, phased plan. Built from secondary sources; items labelled verified-secondary or unverified.
- docs/INTENDED_USE.md (draft): intended-use statement, exclusions, claims policy, features needing a classification opinion.
- risk/hazard_log.json: 18 hazards with mitigations, verification cases and honest implemented/planned status.
- docs/readiness/gates.json (48 gates) and tools/readiness_report.py with integrity checks; CI runs it.
- Status unchanged: NOT_READY; PRODUCTION_READY false.

## [0.5.0] - 2026-12-21
### Added
- Live assistant system prompt v0.1 (draft) aligned with the safety policy: no doses, no ranked diagnoses, 112 first, Tele-MANAS 14416 as counselling only, crisis and distorted-belief handling, prompt-injection resistance.
- Tool contracts (schemas/tools.json) with consent gating, verified-provider outputs and model-cannot-confirm bookings; contract checker; ADR 0002.
- Evaluation suite seed (15 cases), eval case schema, hard-fail harness, harness self-tests in CI.
- Status unchanged: NOT_READY. No model evaluated. No clinical approval.

## [0.4.0] - 2026-12-21
### Added
- 13 evidence records from the NCVBDC dengue clinical guideline 2023 (mirror copy) and 1 from the MHA ERSS 112 page; MHA ERSS page now verified.
- Validator dose guard for evidence and unreviewed assistant replies, with failing fixtures.
- docs/PILOT_DENGUE_SPEC.md (pilot batch design, generation blocked until clinician approval).
### Changed
- Safety policy: dose figures are never stated; earlier label-level OTC dose allowance withdrawn.
- Status unchanged: NOT_READY.

## [0.3.0] - 2026-12-21
### Added
- India-specific sources: Tele-MANAS (verified), MHA ERSS/112 (partial), NCVBDC dengue 2023 (partial). Two Tele-MANAS evidence records. Verification notes documenting a long-number conflict and unverified 108 status. Coverage tool and matrix.
### Changed
- Safety policy emergency-number guidance: lead with 112, do not present 108 as universal, Tele-MANAS is counselling not emergency, use 14416 only.
- Status unchanged: NOT_READY.

## [0.2.0] - 2026-12-21
### Added
- Evidence schema, first verified source (WHO dengue fact sheet) and 8 pending-review evidence records, six versioned prompts, review and QA workflows, safety evaluation framework, splitting, data dictionary, limitations, dataset card, tools (manifest, split, dedupe, release gate), CI hardening.
- Status unchanged: NOT_READY. No records, no clinical approval.

## [0.1.0] - 2026-12-21
### Added
- Initial architecture, safety policy, taxonomy, canonical record schema v1.0, source registry schema, validator, CI workflow.
- Status: NOT_READY. No records generated. No clinical approval.
