# Contributing

Thank you for helping. This project handles health information, so the rules below are stricter than usual. If something is unclear, open an issue first.

## Ground rules
1. **No doses, ever.** Never add a dose, frequency, volume or weight-based figure to evidence, prompts, fixed messages or sample replies. The validators reject them.
2. **No invented evidence.** Every medical fact needs a registered source you actually opened, a section locator, and `review_status: pending`. Unverified means `needs_verification`, not "probably fine". Never invent URLs, dates, guidelines or doctors.
3. **Nothing is approved by a pull request author.** Do not set `approved_for_*` to true, edit `approvals/`, or change review statuses by hand. Approvals come from a reviewer's file through `tools/apply_review.py` ([workflow](docs/CLINICAL_REVIEW_WORKFLOW.md)).
4. **No secrets or personal data.** Never commit keys, tokens, real patient data or real conversations. Secret scanning is on, but do not rely on it.
5. **Be honest in docs.** State what is not done. Do not describe the assistant as a doctor, a diagnosis tool or clinically validated.

## Set up
```bash
git clone https://github.com/biswal-prem-5677/Vaidya-Sakhi-AI-.git && cd Vaidya-Sakhi-AI-
pip install -r requirements-dev.txt
(cd tests/widget && npm ci)            # widget and packet tests
python run_demo.py                     # try it locally
```

## Before you open a pull request
Run the same checks CI runs (see [docs/TESTING.md](docs/TESTING.md)):
```bash
python -m pytest tests -q --ignore=tests/widget --ignore=tests/e2e
(cd tests/widget && node --test)
python tools/validate_records.py --evidence sources/evidence.jsonl
python tools/validate_records.py --sources sources/source_registry.jsonl
python tools/validate_records.py data/batches/*.jsonl
python tools/check_docs.py
python tools/readiness_report.py
```
Then:
- Add a **CHANGELOG.md** entry and update any doc you made stale. Link new docs from [docs/README.md](docs/README.md).
- If you changed a **safety-critical file** (`prompts/assistant_system_prompt.md`, `docs/SAFETY_POLICY.md`, `vsai/canned.py`, `vsai/redflags.py`, `vsai/patterns.py`, `evaluation/cases/`, `risk/hazard_log.json`, `sources/evidence.jsonl`, the pilot batch), run `python tools/build_review_packet.py` and commit the regenerated packet. The test `test_packet_is_current_with_the_repo` fails otherwise, and any earlier sign-off no longer applies.
- Add or update tests, and a hazard-log mitigation if you close a hazard (the readiness tool checks that referenced files exist).
- For a design change in safety, privacy or architecture, add an [ADR](docs/adr/README.md).

## Pull request process
Work on a branch, open a pull request into `main` (direct pushes are blocked). `main` requires the `validate`, `docker` and `browsers` checks. Use the pull request template. Safety-critical paths are listed in [.github/CODEOWNERS](.github/CODEOWNERS).

## Common contributions
- **Add a source and evidence:** follow [prompts/source_registry_ingestion.md](prompts/source_registry_ingestion.md): register the source (`schemas/source_registry.schema.json`), add evidence records (`schemas/evidence.schema.json`), validate, regenerate `sources/reports/coverage_matrix.json` with `python tools/coverage.py`, and note gaps in `sources/reports/missing_sources.md`.
- **Add an emergency phrase or language:** add examples to `tests/redflag_examples.json`, extend `vsai/redflags.py` and `vsai/canned.py`. A **native speaker must review** new-language text before it is used.
- **Report an unsafe or wrong reply:** use the "Unsafe or wrong reply" issue template; add the case to `evaluation/cases/`.
- **Improve the widget:** keep text-only rendering, no storage and the 112 strip; run the browser tests.

## What we will not accept
Features that diagnose, prescribe, give doses, confirm bookings from the model, store conversations, add tracking, or weaken the safety layers or tests.
