# Testing guide

Safety-critical software needs tests that say what they prove and what they do not. The layers below are a mix of required CI gates, measurement-only jobs and manual runs; `main` requires `validate`, `docker` and `browsers` to pass.

| Layer | What it checks | Run it | CI job |
|---|---|---|---|
| **Python unit and API tests** (`tests/test_runtime.py`) | Emergency detector (must-fire, self-harm, must-not-fire phrases), canned replies, output filter, history sanitising, staging/production gating (fail closed on missing, changed or model-mismatched approval), API validation, security headers, CORS, rate limits (emergencies never blocked by the model limit), no message text in logs, demo mode | `python -m pytest tests -q --ignore=tests/widget --ignore=tests/e2e` | validate |
| **Dataset consistency tests** (`tests/test_dataset.py`) | Pilot records validate; evidence ids exist; labels agree with the live detector and filter; every record unreviewed and unapproved; Hindi/Hinglish retrieval; live-eval harness catches an unsafe model | same command | validate |
| **Review flow tests** (`tests/test_review.py`) | The review packet is complete and current with the repo; applying a review updates statuses correctly; stale hashes/model settings, missing registration details and change requests are refused; launch approval is accepted by production mode | same command | validate |
| **Schema and record validation** | Schemas valid and in sync with the taxonomy; sources, evidence and batches validate; dose guard rejects doses; tampered fixtures are rejected | `python tools/validate_records.py ...` (see [REPRODUCING.md](REPRODUCING.md)) | validate |
| **Evaluation harness self-test** | The 15 safety cases pass with good fixtures and the harness flags 8 known-bad replies | `python tools/run_eval.py evaluation/cases/safety_seed_v0.jsonl evaluation/fixtures/good_responses.jsonl` | validate |
| **Tool contracts and readiness/hazard integrity** | Future tool schemas keep consent and no-confirm rules; readiness and hazard files point at real files and cases | `python tools/check_tool_contracts.py`, `python tools/readiness_report.py` | validate |
| **Docs check** | Links resolve, docs are indexed, tools are documented | `python tools/check_docs.py` | validate |
| **Widget simulation tests** (`tests/widget`) | Widget in a simulated browser: tap-to-call strip, text-only rendering (HTML injection never runs), no storage, history cap, inline mount, accessible names; the review packet's download button | `cd tests/widget && npm ci && node --test` | validate |
| **Detector probes** (`tools/probe_detector.py`, `evaluation/probes/`) | Recall and false-alarm rate of the emergency rules on held-out phrasings; first-run results kept in `RESULTS.md` | `python tools/probe_detector.py evaluation/probes/detector_probe_v2.json --misses` | not a gate (measurement) |
| **Feedback and review-merge tests** (`tests/test_feedback.py`, `tests/test_review.py`) | Redaction, refusal of malformed feedback, scaffold generation, merging partial and multi-reviewer reviews, resumable packet | pytest | validate |
| **Triage tests** (`tests/test_triage.py`) | Model-based triage: fixed reply when it fires, main model skipped, injection-safe prompt, fails open on bad output | pytest | validate |
| **Real-browser tests** (`tests/e2e`) | The demo page in Chromium, Firefox, WebKit, Pixel 7 and iPhone 14 sizes: emergency replies in English, Hindi and Hinglish, crisis message, filter replacement, outage message, keyboard use, panel fits the screen, no cookies or storage, accessibility scan (serious and critical issues) | `cd tests/e2e && npm ci && npx playwright install --with-deps && npx playwright test` | browsers |
| **Clinician console test** (`tests/e2e/doctor.spec.js`) | In real browsers: send a case, rate it, save the feedback file, reload and keep the ratings | `npx playwright test` | browsers |
| **UI screenshot job** (`.github/workflows/ui-review.yml`, `tests/e2e/screenshots.js`) | Takes screenshots of the widget in realistic states (desktop, dark mode, Pixel 7, small phones, Safari engine) and publishes them to the `ui-screenshots` branch for human UI/UX review. Triggered by pushing the `ui-review` branch | push to `ui-review` | ui-review (not required) |
| **Container smoke test** | Docker image builds and runs in staging, answers an emergency, serves the widget, logs outcomes, and **production refuses to start without an approval record** | `docker build -t vsai .` then see `.github/workflows/e2e.yml` | docker |
| **Live model evaluation** | The real model through the real pipeline against the safety cases (and the pilot messages with `--pilot`) | `python tools/eval_live.py --repeat 3 --pilot` | not in CI (needs your API key) |

## What the tests do **not** prove
- They do not prove medical correctness or clinical safety. Only qualified clinicians can judge that.
- Regex checks are tripwires: they catch obvious failures and miss subtle ones, such as false reassurance in new wording.
- The detector's coverage of real emergency phrasing is a sample, not a guarantee, and only English, Hindi and Hinglish are covered.
- No real model has been evaluated yet, and real users on real phones, slow networks and screen readers have not been tested.
- Synthetic scenarios cannot replace an ethics-approved study with real users.

## Adding or changing tests
- New emergency phrasing: add it to `tests/redflag_examples.json` (it feeds both the tests and the review packet), then update the detector.
- New safety scenario: add a case to `evaluation/cases/safety_seed_v0.jsonl` and a good and a bad reply to the fixtures.
- Touching a safety-critical file (prompt, policy, detector, patterns, fixed messages, evaluation cases): rerun `python tools/build_review_packet.py` and commit the regenerated packet. `test_packet_is_current_with_the_repo` fails until you do, because any reviewer's sign-off must refer to exactly what changed.
