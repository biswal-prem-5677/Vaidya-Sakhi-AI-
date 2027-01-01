# Known limitations

Honest list, organised by area, as of the current `main`. If something here is wrong or stale, fix it in the same pull request as the change.

## Product status
- **Staging only.** No registered clinician, psychiatrist or native-language reviewer has approved any content, so production mode cannot start.
- **Not a medical device, not medical advice.** Regulatory path (information service vs device), legal review, security audit and DPDP compliance are not done ([REGULATORY_ROADMAP.md](REGULATORY_ROADMAP.md)).

## The model
- **No trained or fine-tuned medical model exists.** The assistant is a general model, steered by a prompt, with retrieval and guardrails ([MODEL.md](MODEL.md)).
- **No real model has been evaluated.** The live evaluation tool (`tools/eval_live.py`) exists but has not been run (needs an API key). Quality in Hindi, Hinglish and especially other Indian languages is unknown.
- The system prompt, including its self-harm and distorted-belief handling, is an unreviewed draft.

## Knowledge and evidence
- 19 sources and 62 evidence records cover 6 of 26 medical areas (dengue and malaria, diabetes, hypertension, tuberculosis, diarrhoea, heart attack and stroke, plus the Tele-MANAS and 112 services). 20 areas have none.
- Most sources are global WHO pages, not Indian clinical guidelines. Only 5 of the 19 sources were opened in full; the others were seen as search excerpts (`partially_verified`). All evidence is `pending` clinical review.
- Acute diabetes emergencies, heart attack and stroke first response, malaria, anaemia, asthma, maternal and child health and more are not covered ([missing sources](../sources/reports/missing_sources.md)).
- Source licences are unreviewed. Sources can contradict themselves (for example paracetamol dosing within one national guideline), so dose content is excluded rather than resolved.
- The NCVBDC dengue guideline was read from an AIIMS-hosted copy; the canonical copy was not compared.

## Safety layers
- **Emergency detector (rules):** English, Hindi and Hinglish only; ignores negation (so "no chest pain" still triggers). **On held-out fresh phrasings it caught only 56 percent of emergencies and 40 percent of self-harm statements** before patterns were extended; 100 percent figures on tuned phrases are not evidence of generalisation ([results](../evaluation/probes/RESULTS.md), [ADR 0003](adr/0003-deterministic-emergency-layer.md)).
- **Model-based triage** (second layer, any language) is built and tested with fakes, but its accuracy with a real model has **not** been measured ([ADR 0007](adr/0007-model-based-triage-second-layer.md)). It adds one model call per message and may over-escalate.
- **Output filter:** regex only; catches doses, stop-medicine advice, doctor claims, booking claims, invented phone numbers; will miss subtly wrong advice.
- **Fixed messages** exist only in English, Hindi and Hinglish; other Indian scripts get an English plus Hindi fallback.
- Retrieval is English keyword matching plus a small glossary; other languages usually retrieve nothing.
- Client-supplied conversation history is untrusted and can influence the model's tone.

## Runtime and widget
- No doctor search or booking exists; the assistant says so and points to the host site's own directory ([TOOL_CONTRACTS.md](TOOL_CONTRACTS.md)).
- Rate limiting is per process and per IP; shared IPs may hit the model limit (emergencies are exempt).
- UI/UX was reviewed from automated screenshots and fixed (see [QUALITY_REPORT.md](QUALITY_REPORT.md)); no real users have tried it.
- Voice uses the browser's built-in speech features, whose quality varies by device and language.
- Browser tests run in CI on Chromium, Firefox, WebKit and two phone sizes. Real phones, slow networks and screen readers have not been tested by people.

## Dataset
- The 42 pilot records are AI-drafted and unreviewed; splits of such a small set are not meaningful ([DATASET_SPLITTING.md](DATASET_SPLITTING.md)).
- Synthetic data cannot establish real-world safety. Vulnerable and mentally unwell users need an expert-designed, ethics-approved evaluation.

## Process
- The approval gate is procedural, not cryptographic ([ADR 0004](adr/0004-hash-bound-launch-approval.md)).
- Hazard severities in the hazard log are proposed, not clinician-confirmed; no residual risk is assessed. `python tools/readiness_report.py` shows the current gate count.
