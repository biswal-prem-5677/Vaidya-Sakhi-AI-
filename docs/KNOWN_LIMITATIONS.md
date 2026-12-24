# Known limitations (2026-12-21)

- No records have been generated and nothing is clinically approved.
- Three sources fully verified (WHO dengue fact sheet, MoHFW Tele-MANAS release, MHA 112 page) and three partially verified (CDC dengue page, ERSS 2.0 guidelines, NCVBDC dengue 2023 mirror copy). 24 evidence records, all pending clinical review. Only infectious disease (dengue) and mental health (Tele-MANAS only) have any evidence; 24 of 26 taxonomy domains have none.
- Source license terms are unreviewed.
- No clinician, safety reviewer, or native-language reviewer has been engaged.
- Emergency numbers and helplines must be re-verified from official sources before any use.
- Validators check structure and metadata integrity only; they cannot judge clinical correctness.
- Synthetic data cannot establish real-world safety. Mentally unwell or vulnerable users need dedicated expert-designed evaluation.
- Legal/regulatory review (India Telemedicine Practice Guidelines, DPDP Act 2023, medical-device rules) has not been done.
- Source guidance can contradict itself (for example paracetamol dosing within one national guideline), so dose content is excluded and gaps are tracked rather than resolved by the model.
- The NCVBDC guideline was read from a hosted copy; the canonical copy has not been compared.
- The live-assistant system prompt (v0.1) and tool contracts are drafts. No backend exists and no model has been evaluated against the seed suite. The suite is a 15-case smoke test with regex screening.
- Handling of self-harm and distorted beliefs in the prompt is not yet reviewed by a mental-health professional.
- Regulatory analysis rests on secondary sources read on 2026-12-23; the CDSCO guidance, DPDP Rules and NHA documents were not opened in primary form. Intended use and device class are undecided. Hazard severities are proposed, not clinician-confirmed, and no residual risk is assessed.
- Production readiness is far off: see tools/readiness_report.py for the current count.
- Runtime: detector covers English, Hindi and Hinglish only, ignores negation (over-escalates), and is a tripwire not a guarantee; output filter is regex; retrieval is English keywords; the widget has been tested in jsdom, not yet on real browsers and phones; no provider directory or booking exists. See docs/RUNTIME_ARCHITECTURE.md.
- Knowledge base (v0.8): 13 sources, 49 evidence records, 5 of 26 domains, all pending clinical review, most from global WHO pages rather than Indian guidelines, 9 of 13 sources only partly verified (search excerpts). Pilot dataset: 42 AI-written draft records, unreviewed.
- No fine-tuned or trained medical model exists; the assistant is a general model plus safety layers and a small verified knowledge base.
- The live model evaluation tool exists but has not been run (needs a real API key).
