# Documentation index

Everything is plain Markdown in this folder unless noted. If you are new, read the **bold** items first.

## Start here
- **[Project README](../README.md)**: what this is, status, quick start
- **[MODEL.md](MODEL.md)**: is "the model" built? what the AI parts are, and why there is no fine-tuned model yet
- **[OWNER_HANDOFF.md](OWNER_HANDOFF.md)**: the short list of things only the owner can do next
- [GLOSSARY.md](GLOSSARY.md): terms and abbreviations (RMP, ABDM, DPDP, SaMD, ...)
- [KNOWN_LIMITATIONS.md](KNOWN_LIMITATIONS.md): what does not work or is not done, honestly
- [../ROADMAP.md](../ROADMAP.md): what is done, next and later

## Safety and clinical
- **[SAFETY_POLICY.md](SAFETY_POLICY.md)**: what the assistant may and must never do
- [INTENDED_USE.md](INTENDED_USE.md): intended-use statement and claims policy (draft; shapes the regulatory position)
- **[CLINICIAN_TESTING.md](CLINICIAN_TESTING.md)**: for doctors: test the assistant in 10 to 15 minutes, rate replies, send feedback
- [CLINICAL_REVIEW_WORKFLOW.md](CLINICAL_REVIEW_WORKFLOW.md): how a doctor reviews and what "approved" means
- [MULTILINGUAL_QA_WORKFLOW.md](MULTILINGUAL_QA_WORKFLOW.md): native-language review and voice checks (Odia drafts for a native speaker: [drafts/ODIA_DRAFTS.md](drafts/ODIA_DRAFTS.md))
- [SAFETY_EVALUATION_FRAMEWORK.md](SAFETY_EVALUATION_FRAMEWORK.md): how safety is tested, hard-fail rules
- [review/CLINICAL_REVIEW_PACKET.html](review/CLINICAL_REVIEW_PACKET.html): the one-file review form for a doctor (open in a browser)
- [QUALITY_REPORT.md](QUALITY_REPORT.md): measured results: tests, detector probes, reply readability, UI/UX findings
- [../evaluation/probes/RESULTS.md](../evaluation/probes/RESULTS.md): held-out detector probe results
- [../risk/hazard_log.json](../risk/hazard_log.json): the hazards, mitigations and test links (machine-readable)

## Engineering
- **[RUNTIME_ARCHITECTURE.md](RUNTIME_ARCHITECTURE.md)**: how a message is handled and the design limits
- [EMBEDDING.md](EMBEDDING.md): putting the widget on a medical page
- [DEPLOYMENT.md](DEPLOYMENT.md): running it, environment variables, going to production mode
- [TOOL_CONTRACTS.md](TOOL_CONTRACTS.md): rules for future doctor-search and booking tools
- [TESTING.md](TESTING.md): every test layer, how to run it, what it does not prove
- [TOOLS.md](TOOLS.md): every script in `tools/` with usage
- [REPRODUCING.md](REPRODUCING.md): rebuild the schemas, dataset and reports from scratch

## Data and evidence
- [ARCHITECTURE.md](ARCHITECTURE.md): the dataset and evidence pipeline
- [DATA_DICTIONARY.md](DATA_DICTIONARY.md): every field of every file format
- [DATASET_SPLITTING.md](DATASET_SPLITTING.md): leakage-safe train/validation/test splits
- [PILOT_DENGUE_SPEC.md](PILOT_DENGUE_SPEC.md): design of the first pilot batch
- [../DATASET_CARD.md](../DATASET_CARD.md): dataset card
- [../sources/reports/](../sources/reports/): verification notes, missing sources, coverage matrix
- [../prompts/](../prompts/): versioned prompts for the assistant and for dataset work

## Regulatory, legal and readiness
- [REGULATORY_ROADMAP.md](REGULATORY_ROADMAP.md): CDSCO, DPDP, ABDM and the two regulatory tracks (not legal advice)
- [LICENSING.md](LICENSING.md): licensing status and options
- [readiness/gates.json](readiness/gates.json): the production-readiness gates (`python tools/readiness_report.py`)

## Decisions
- [adr/README.md](adr/README.md): index of architecture decision records

## Maintaining the docs
`python tools/check_docs.py` (also run in CI) fails if a relative link is broken, a document is missing from this index, or a script in `tools/` is not described in [TOOLS.md](TOOLS.md). When you change a safety-critical file, also regenerate the review packet (see [CONTRIBUTING.md](../CONTRIBUTING.md)).
