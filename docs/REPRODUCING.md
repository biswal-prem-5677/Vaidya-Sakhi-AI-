# Reproducing everything

From a clean clone. Requires Python 3.12 and (for widget and browser tests) Node 22.

```bash
pip install -r requirements-dev.txt

# schemas (generated from taxonomy) and validation
python tools/build_schemas.py
python tools/validate_records.py --check-schemas
python tools/validate_records.py --sources  sources/source_registry.jsonl
python tools/validate_records.py --evidence sources/evidence.jsonl
python tools/validate_records.py data/batches/pilot_v0_1.jsonl

# coverage, dataset reports
python tools/coverage.py > sources/reports/coverage_matrix.json
python tools/dedupe.py   data/batches/pilot_v0_1.jsonl
python tools/split_dataset.py data/splits data/batches/pilot_v0_1.jsonl
python tools/manifest.py data/batches/pilot_v0_1.jsonl > data/manifest.json
python tools/release_gate.py data/batches/pilot_v0_1.jsonl

# rebuild the draft pilot dataset and the clinician review packet
python tools/build_pilot_batch.py
python tools/build_review_packet.py

# safety evaluation (harness self-test; add a real model with tools/eval_live.py)
python tools/run_eval.py evaluation/cases/safety_seed_v0.jsonl evaluation/fixtures/good_responses.jsonl
python tools/check_tool_contracts.py
python tools/readiness_report.py
python tools/check_docs.py

# tests
python -m pytest tests -q --ignore=tests/widget --ignore=tests/e2e
(cd tests/widget && npm ci && node --test)
(cd tests/e2e && npm ci && npx playwright install --with-deps && npx playwright test)
```

## Order of work for new content
Approve schema and policy → verify sources → extract evidence → pilot batch (small, one domain) → automated audit → clinician and native-language review through the packet → apply the review → only then scale. Pin prompt versions and record the model and date for every generated batch. See [CLINICAL_REVIEW_WORKFLOW.md](CLINICAL_REVIEW_WORKFLOW.md).
