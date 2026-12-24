# Vaidya Sakhi AI

A multilingual (Indian languages, Hinglish, English) health-information **chat and voice** assistant, and the **dataset engineering framework** used to train and evaluate it safely.

> **Vaidya Sakhi AI is not a doctor.** It does not diagnose, prescribe, or validate doses. It provides general health education, emergency warning-sign recognition, and healthcare navigation, and routes every individual clinical decision to a qualified registered medical practitioner (RMP).

Remaining human steps: `docs/OWNER_HANDOFF.md`. Doctor review file: `docs/review/CLINICAL_REVIEW_PACKET.html` (regenerate with `python tools/build_review_packet.py`; apply a response with `python tools/apply_review.py`). Live model test: `python tools/eval_live.py`.

## Status

| Area | Status |
|---|---|
| Architecture and safety policy | Draft v0.1, awaiting clinical advisor review |
| Canonical record schema | Draft v1.0, awaiting approval |
| Source registry | 6 sources (3 verified, 3 partially verified); 24 evidence records, all pending clinical review |
| Dataset records | **None generated**; blocked until schema and policy are approved |
| Clinical approval | **None** |

Release decision: `NOT_READY`.

Production readiness: tracked in `docs/readiness/gates.json` and `risk/hazard_log.json`; run `python tools/readiness_report.py`. Regulatory plan: `docs/REGULATORY_ROADMAP.md`. Intended use (draft): `docs/INTENDED_USE.md`.

## Principles

1. Safety before scale: no bulk generation before schema, policy, and sources are approved.
2. No invented evidence: never fabricate URLs, PMIDs, DOIs, guidelines, labels, or doctors.
3. Nothing is auto-approved: `approved_for_training` / `approved_for_evaluation` change only via recorded human review.
4. Emergency first: clarifying questions never delay escalation.
5. No fake actions: no booking, provider, or slot unless a verified tool returned it.
6. Auditable: failed records are preserved with findings, never silently deleted.
7. Synthetic data is labelled synthetic and is not a clinical knowledge base.

## Layout

```
docs/        architecture, safety policy, ADRs
schemas/     JSON Schemas
taxonomy/    domains, task types, enums
prompts/     versioned prompts (generation, audit, red-team, live assistant draft)
sources/     source registry + extraction outputs
data/        batches + manifests (only reviewed data promoted)
evaluation/  test suites, adversarial sets, reports
tools/       validators, eval harness, pipeline scripts
```

## Quick start

```bash
pip install jsonschema
python tools/validate_records.py data/batches/*.jsonl
```

Never commit tokens, API keys, patient data, or real conversations.

## Try it in one minute (no API key, nothing leaves your computer)
```bash
git clone https://github.com/biswal-prem-5677/Vaidya-Sakhi-AI-.git && cd Vaidya-Sakhi-AI-
pip install -r requirements.txt
python run_demo.py                 # opens http://127.0.0.1:8000/demo
```
The demo uses a stand-in model, so answers are not real; the emergency detector, output filter and widget are the real ones. `python run_demo.py --live` uses a real model (needs `ANTHROPIC_API_KEY` and `VSAI_MODEL` in your environment). Staging only; never for real patients.

## Runtime and embeddable widget (staging by default)
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=... VSAI_MODEL=<evaluated model id>
uvicorn vsai.app:app --port 8000          # then see docs/EMBEDDING.md
```
Production mode refuses to start without a clinician approval record matching the exact safety files (`docs/DEPLOYMENT.md`). Architecture and limits: `docs/RUNTIME_ARCHITECTURE.md`.
