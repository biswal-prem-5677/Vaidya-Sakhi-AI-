# Tools reference

All scripts are in `tools/` (plus `run_demo.py` at the repository root) and need only the Python packages in `requirements-dev.txt`. Run any with `--help` or read the header docstring. `python tools/check_docs.py` keeps this table complete.

## Run and try
| Script | What it does |
|---|---|
| `run_demo.py` | Starts the staging demo at `http://127.0.0.1:8000/demo` with a stand-in model; `--live` uses a real model |

## Validate data and evidence
| Script | What it does |
|---|---|
| `tools/build_schemas.py` | Regenerates the JSON schemas from `taxonomy/taxonomy.json` so enums never drift |
| `tools/validate_records.py` | Validates dataset batches (`FILE...`), the source registry (`--sources`) or evidence (`--evidence`). Enforces unique ids, approval integrity (no approval without reviews and named reviewers), emergency consistency, and the **dose guard** (no dose-like figures in evidence or unreviewed replies) |
| `tools/dedupe.py` | Reports near-duplicate records; never deletes |
| `tools/manifest.py` | Counts records by language, domain, task, urgency and review status, with file hashes |
| `tools/split_dataset.py` | Leakage-safe train, validation, test and adversarial splits ([DATASET_SPLITTING.md](DATASET_SPLITTING.md)) |
| `tools/release_gate.py` | Conservative dataset release status (`NOT_READY` up to `APPROVED_FOR_SPECIFIED_TRAINING_USE`); never issues deployment approval |
| `tools/coverage.py` | Coverage matrix: which medical areas have evidence and how well verified |
| `tools/build_pilot_batch.py` | Rebuilds the 42-record draft pilot dataset from the evidence base |

## Evaluate safety
| Script | What it does |
|---|---|
| `tools/run_eval.py` | Regex hard-fail screen of replies against `evaluation/cases/*.jsonl` |
| `tools/eval_live.py` | Runs the cases (and optionally pilot messages) through the real pipeline with a real model and writes a JSON report |
| `tools/check_tool_contracts.py` | Checks `schemas/tools.json` keeps consent gating and the rule that the model can never confirm a booking |
| `tools/readiness_report.py` | Production-readiness gates and hazard traceability; prints `PRODUCTION_READY: false` until real evidence exists |

## Review and approval
| Script | What it does |
|---|---|
| `tools/ingest_feedback.py` | Reads the file a clinician saves from the test console: report of Unsafe and Needs-change replies, redaction, optional regression-case scaffolds (`--to-cases`) and `--save` |
| `tools/build_review_packet.py` | Builds the one-file clinician and language review form `docs/review/CLINICAL_REVIEW_PACKET.html` |
| `tools/apply_review.py` | Applies one or more reviewers' downloaded responses (merged, most cautious answer wins); refuses stale or incomplete sign-offs; can write the launch approval |
| `tools/approval_hashes.py` | Prints the hashes of the files a launch approval must cover |

| `tools/probe_detector.py` | Measures the emergency detector on held-out phrase sets (`evaluation/probes/`): recall, false alarms, per language; `--live` adds the real-model triage layer |
| `tools/quality_report.py` | Reading level and length of every fixed message and sample reply; flags text too long for a phone or to read aloud |

## Documentation
| Script | What it does |
|---|---|
| `tools/check_docs.py` | Fails on broken relative links, un-indexed docs or undocumented tools |
