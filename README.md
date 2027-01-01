<p align="center">
  <img src="docs/assets/banner.svg" alt="Vaidya Sakhi AI: safety-first health information in Indian languages" width="100%">
</p>

<p align="center">
  <a href="https://github.com/biswal-prem-5677/Vaidya-Sakhi-AI-/actions/workflows/validate.yml"><img alt="validate" src="https://github.com/biswal-prem-5677/Vaidya-Sakhi-AI-/actions/workflows/validate.yml/badge.svg"></a>
  <a href="https://github.com/biswal-prem-5677/Vaidya-Sakhi-AI-/actions/workflows/e2e.yml"><img alt="browsers and container" src="https://github.com/biswal-prem-5677/Vaidya-Sakhi-AI-/actions/workflows/e2e.yml/badge.svg"></a>
  <img alt="status" src="https://img.shields.io/badge/status-staging%20only-orange">
  <img alt="clinical review" src="https://img.shields.io/badge/clinical%20review-not%20done-red">
  <img alt="license" src="https://img.shields.io/badge/license-not%20yet%20chosen-lightgrey">
</p>

# Vaidya Sakhi AI

A multilingual **health-information assistant** (chat and voice) that can be embedded in medical web pages, together with the **safety framework, evidence base and review process** needed to build it responsibly. It is designed for people in India: English, Hindi and Hinglish today, other Indian languages planned.

> ## ⚠️ Read this first
> **Vaidya Sakhi AI is not a doctor and must not be used for real patients yet.**
> No clinician or native-language reviewer has approved any content. The service therefore starts only in a clearly labelled **staging mode**, and **production mode refuses to start** until a named, registered medical practitioner signs off on the exact safety files ([how](docs/CLINICAL_REVIEW_WORKFLOW.md)).
> It does not diagnose, prescribe, give medicine doses, or tell anyone to start, stop or change a medicine. In an emergency, call **112**.

## What it does

- **Answers general health questions** in plain language, in the language the person writes in, and says clearly what it cannot do.
- **Recognizes emergencies first.** A rule-based detector (English, Hindi, Hinglish) plus a model-based safety check (any language) answer chest pain, trouble breathing, bleeding, self-harm statements and similar with a pre-written **112 / support message, without calling the AI model**, so it cannot be talked out of it.
- **Blocks unsafe AI replies** (doses, "stop your medicine", claims to be a doctor, fake booking confirmations, invented phone numbers) and replaces them with a safe message.
- **Grounds answers in labelled evidence notes** taken from public sources (WHO, India's NCVBDC and MoHFW), with the source and review status always recorded.
- **Embeds with one script tag**: an accessible chat widget with an always-visible tap-to-call 112 strip, no cookies or browser storage, and text-only rendering.
- **Keeps no conversations.** The server is stateless and logs contain outcomes only, never message text.

## How a message is handled

```mermaid
flowchart LR
  P[Person on a medical website] --> W[Chat widget]
  W --> S[Server]
  S --> D{Emergency or crisis wording?}
  D -- yes --> C["Fixed 112 / support message<br/>(AI model is NOT called)"]
  D -- no --> T{"Model safety triage<br/>(any language)"}
  T -- yes --> C
  T -- no --> M["AI model + labelled evidence notes"]
  M --> F{Output safety filter}
  F -- unsafe --> B[Safe replacement message]
  F -- ok --> R[Reply]
  M -- error or timeout --> U["'Try again, call 112 if urgent'"]
```

Details and honest limits: [docs/RUNTIME_ARCHITECTURE.md](docs/RUNTIME_ARCHITECTURE.md).

## Try it in one minute (nothing leaves your computer)

```bash
git clone https://github.com/biswal-prem-5677/Vaidya-Sakhi-AI-.git
cd Vaidya-Sakhi-AI-
pip install -r requirements.txt
python run_demo.py          # opens http://127.0.0.1:8000/demo
```

The demo uses a **stand-in model** (no API key), so normal answers are placeholders, but the emergency detector, output filter and widget are the real ones. The demo page lists phrases to try. `python run_demo.py --live` uses a real model (needs `ANTHROPIC_API_KEY` and `VSAI_MODEL` in your environment). Staging only.

## Embed it in a page

```html
<script src="https://your-server.example/widget.js" data-api="https://your-server.example" defer></script>
```

Full guide, CSP notes, privacy duties of the host page and a go-live test list: [docs/EMBEDDING.md](docs/EMBEDDING.md). Deployment (Docker, one-click Render blueprint, environment variables): [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Where the project stands

| Area | Status |
|---|---|
| Runtime server, emergency layer, output filter, widget | Built and tested (unit, API, browser and container tests in CI) |
| AI model | A general-purpose model accessed through an API, steered by a safety prompt. **No medical model has been trained or fine-tuned** ([why](docs/MODEL.md)) |
| Evidence base | 19 public sources, 67 evidence records, 6 of 26 medical areas; all awaiting clinical review ([coverage](sources/reports/coverage_matrix.json)) |
| Draft sample conversations | 42 records (English, Hindi, Hinglish), unreviewed |
| Clinician testing | A staging-only [test console](docs/CLINICIAN_TESTING.md) lets doctors try the assistant and rate replies in 10 to 15 minutes |
| Formal clinical and native-language review | **Not done.** A one-file [review packet](docs/review/CLINICAL_REVIEW_PACKET.html) (resumable, can be split between reviewers) is ready |
| Real-model safety evaluation | Tool ready ([`tools/eval_live.py`](tools/eval_live.py)); **not yet run**. Measured results so far: [docs/QUALITY_REPORT.md](docs/QUALITY_REPORT.md) |
| Doctor search and booking | Not built (the host site provides its own directory) |
| Regulatory, legal, security audit | Planned, not done ([roadmap](docs/REGULATORY_ROADMAP.md)) |

Track production readiness with `python tools/readiness_report.py` (it prints `PRODUCTION_READY: false` until real evidence exists). Known gaps: [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md). Plan: [ROADMAP.md](ROADMAP.md).

## Documentation

Start at the **[documentation index](docs/README.md)**. Highlights:

| If you want to… | Read |
|---|---|
| understand what the assistant may and may not do | [Safety policy](docs/SAFETY_POLICY.md), [Intended use](docs/INTENDED_USE.md) |
| know whether "the model" is built | [docs/MODEL.md](docs/MODEL.md) |
| review the content as a doctor or language reader | [Clinical review workflow](docs/CLINICAL_REVIEW_WORKFLOW.md) |
| see what only the owner can do next | [Owner handoff](docs/OWNER_HANDOFF.md) |
| contribute | [CONTRIBUTING.md](CONTRIBUTING.md) |
| report a security or safety problem | [SECURITY.md](SECURITY.md) |
| run the tests and tools | [Testing](docs/TESTING.md), [Tools](docs/TOOLS.md) |
| understand the terms | [Glossary](docs/GLOSSARY.md) |

## Repository map

```
vsai/         runtime server: detector, filters, canned messages, model client, retrieval, modes
widget/       embeddable chat widget and demo page
prompts/      versioned prompts (live assistant + dataset generation, audit and red-team prompts)
sources/      source registry, evidence records, verification and coverage reports
data/         draft dataset batches (unreviewed)
evaluation/   safety test cases and fixtures
risk/         hazard log (ISO 14971 style starting point)
schemas/      JSON schemas for records, evidence, sources, evaluation cases and tool contracts
taxonomy/     medical domains, task types, languages, enums
approvals/    launch approval template (production mode needs a real, signed record)
tools/        validators, dataset tools, review packet and live-evaluation tools
tests/        Python, widget (jsdom) and browser (Playwright) tests
docs/         all documentation, decision records and the clinician review packet
```

## Principles

1. **Safety before scale.** Emergencies are handled by code, not by the model.
2. **No invented evidence.** Every medical fact points to a registered source and a review status; doses are never extracted or stated.
3. **Nothing is auto-approved.** Approval needs a named person, is bound to file hashes, and is recorded in git.
4. **Honest status.** Staging is labelled, limits are documented, and the readiness tool cannot be talked into saying "ready".
5. **Privacy by default.** No stored conversations, no cookies, no tracking.

## Contributing, security and conduct

[CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [CHANGELOG.md](CHANGELOG.md) · [Licensing](docs/LICENSING.md) (no license has been chosen yet, so all rights are reserved by default)

## Disclaimer

This project provides general health information for research and development. It is not medical advice, not a medical device, and not a substitute for a qualified clinician. Content was drafted with AI assistance and has not been clinically reviewed.
