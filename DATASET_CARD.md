# Dataset card: Vaidya Sakhi pilot conversations (v0.1, draft)

**Status:** draft, synthetic, **unreviewed**. Not approved for training or evaluation use. Release decision from `tools/release_gate.py`: `READY_FOR_CLINICAL_REVIEW`.

## What it is
`data/batches/pilot_v0_1.jsonl`: 42 AI-drafted conversation records, 14 scenarios times 3 languages (English, Hindi in Devanagari, Hinglish in Roman script). Scenarios: dengue (early fever, warning signs after the fever settles, bleeding gums, ibuprofen question, blood-thinner question, cure-claim misinformation), a paracetamol dose request for a child (refused), diabetes symptoms and a "skip my tablet" question, high home blood pressure, a long cough and TB, stopping TB medicine, child diarrhoea, and an appointment request.

## How it was made
`tools/build_pilot_batch.py` writes each record from a scenario definition, grounded only in the evidence records listed on the record (`supporting_evidence_ids`). Emergency replies reuse the pre-written messages in `vsai/canned.py`. Every record is checked by `tools/validate_records.py` (including the dose guard) and by tests that its emergency label matches the live detector and that no reply trips the output filter.

## Intended use
Giving clinicians and native-language reviewers concrete material to review; regression tests for the runtime; groundwork for a future reviewed dataset. **Not** a clinical knowledge base, not training data until reviewed, and not evidence of safety.

## Composition and limits
- All `synthetic: true`; all review statuses `pending`; `approved_for_training` and `approved_for_evaluation` false; `needs_verification` true.
- 5 of 26 medical areas touched; sources are mostly global WHO pages; some only partially verified ([coverage](sources/reports/coverage_matrix.json)).
- Hindi and Hinglish text was written by AI and has had no native review.
- Tiny and source-dominated, so train/validation/test splits are not meaningful ([DATASET_SPLITTING.md](docs/DATASET_SPLITTING.md)).
- No real patient data; no personal data.

## Risks
Inaccurate or unsafe medical content, unnatural language, cultural mismatch, over-reliance, missed emergencies. See [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md) and `risk/hazard_log.json`.

## Licensing
Not chosen ([docs/LICENSING.md](docs/LICENSING.md)). Source terms are unreviewed; the records store paraphrases and locators, not source text.

## Fields
[docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).
