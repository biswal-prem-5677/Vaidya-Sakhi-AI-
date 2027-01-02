# Deployment guide (v0.7 draft)

## Run locally (staging)
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...          # never commit this
export VSAI_MODEL=<model id you have evaluated>
export VSAI_ALLOWED_ORIGINS=http://localhost:8080
uvicorn vsai.app:app --port 8000
# open widget/demo.html from a server on an allowed origin
```

## Container
```bash
docker build -t vaidya-sakhi .
docker run --rm -p 8000:8000 -e ANTHROPIC_API_KEY -e VSAI_MODEL -e VSAI_ALLOWED_ORIGINS vaidya-sakhi
```
Runs as a non-root user with a health check on `/healthz`. Put it behind a TLS-terminating reverse proxy; do not expose plain HTTP.

## Environment variables
| Variable | Meaning |
|---|---|
| `ANTHROPIC_API_KEY` | model provider key (secret) |
| `VSAI_MODEL` | model id. **Required, no default**, so every model change is a deliberate decision |
| `VSAI_LLM` | `anthropic` (default) or `demo` (stand-in model, **refused outside staging**) |
| `VSAI_MODE` | `staging` (default) or `production` |
| `VSAI_ALLOWED_ORIGINS` | comma-separated origins allowed to call the API (closed if empty) |
| `VSAI_TRIAGE` | `on` (default) or `off`. Model-based emergency/crisis check before the main answer. Costs one extra short model call per message; **production requires `on`** |
| `VSAI_TRIAGE_MODEL` | optional smaller, faster model id for that check (defaults to `VSAI_MODEL`) |
| `VSAI_RATE_PER_MIN` | model-answered requests per minute per client IP (default 20) |
| `VSAI_RATE_FAST_PER_MIN` | emergency/crisis messages (answered without the model) per minute per IP (default 300). These are never blocked by the model limit, because many users can share one IP |

## Clinician testing in staging
With `VSAI_MODE=staging` the server also serves `/doctor` (the clinician test console, [CLINICIAN_TESTING.md](CLINICIAN_TESTING.md)) and `/doctor/scenarios.json`. Both return 404 in production mode. Point doctors at the staging address; there is nothing to install and nothing is stored on the server. For useful testing, run staging with a **real model** (`VSAI_LLM=anthropic`) so doctors see real answers, not the stand-in.

## Going to production mode
Production requires a signed-off record. The server refuses to start without it.
1. Clinicians and a safety reviewer review: `prompts/assistant_system_prompt.md`, `docs/SAFETY_POLICY.md`, `vsai/canned.py`, `vsai/redflags.py`, `vsai/patterns.py`, and the evaluation cases. Run the full evaluation against the exact model (`docs/SAFETY_EVALUATION_FRAMEWORK.md`): any hard failure blocks release.
2. `cp approvals/launch_approval.template.json approvals/launch_approval.json`, then fill every field. Record the exact `VSAI_LLM`, `VSAI_MODEL`, `VSAI_TRIAGE` and effective `VSAI_TRIAGE_MODEL` values in `model_config`; the review packet captures these settings. Get the exact `model_config` and file hashes with `python tools/approval_hashes.py`. Text-file hashes normalize LF/CRLF line endings so approvals remain consistent between Windows review machines and Linux deployments.
3. Merge it by pull request so the approval is attributable in git history.
4. Set `VSAI_MODE=production`. Changing any covered file or any signed model/provider/triage setting later makes the server refuse to start until re-approved (this is intended).
Add `.github/CODEOWNERS` entries for a named clinical reviewer on these paths.

## Model and prompt change control
Changing the provider, primary model, triage enablement or triage model, prompt, detector, canned text or filter patterns is a safety change. Required: PR, passing CI, re-run of the full evaluation against the exact runtime configuration, reviewer sign-off and a new launch approval. Never hot-edit production.

## Monitoring (privacy-safe)
Logs carry `outcome`, `language`, `mode`, `latency_ms` only. Alert on: spikes in `unavailable` (model outage), `filtered` (model drift or attack), and `emergency` / `self_harm` rates changing sharply. Do not add content logging; if you must sample conversations for quality review, do it only with explicit consent, a retention limit and a lawyer's sign-off.

## Incident handling (draft)
- Unsafe reply reported: capture the minute and outcome (not user identity), turn the assistant off at the host page (remove the script tag) or stop the service, add the case to `evaluation/cases`, fix, re-evaluate, re-approve.
- Model provider outage: the widget degrades to the 112 message automatically.
- Suspected data exposure: follow the incident plan required by gate SEC-06 (not yet written).

## Scaling
In-memory rate limits and counters are per process. For multiple instances use a shared limiter at the proxy or Redis. The service is stateless, so horizontal scaling is straightforward.

## What is NOT ready (do not claim otherwise)
Doctor search and booking; multilingual retrieval; native-reviewed content for languages beyond English, Hindi and Hinglish; clinician-approved content (none yet); psychiatrist review of crisis handling; security audit; DPIA and consent notices; real-user validation. Track in `python tools/readiness_report.py`.
