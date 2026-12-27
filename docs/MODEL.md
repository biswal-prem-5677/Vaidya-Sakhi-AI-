# What "the model" is (and is not)

**Short answer: there is no trained or fine-tuned medical AI model in this project.** The assistant is a general-purpose language model, accessed through an API, wrapped in safety code and given a small, labelled evidence base. This document explains each part so nobody has to guess.

## The parts

| Part | What it is | Where | Status |
|---|---|---|---|
| Language model | A general-purpose model (model id set by `VSAI_MODEL`, no default) called through the provider's API | `vsai/llm.py` | Not trained by us. Not yet evaluated by us (needs an API key; see [`tools/eval_live.py`](../tools/eval_live.py)) |
| Behaviour instructions | The system prompt that tells the model its role, languages, tone, emergency rules, medicine rules, crisis handling | [`prompts/assistant_system_prompt.md`](../prompts/assistant_system_prompt.md) | Draft, unreviewed by clinicians or a psychiatrist |
| Emergency detector | Deterministic rules for English, Hindi, Hinglish; runs before the model | `vsai/redflags.py` | Built, tested, unreviewed |
| Model safety triage | A short, separate model call that flags emergencies and crisis in any language when the rules did not | `vsai/triage.py` | Built and tested with fakes; **accuracy with a real model not measured** |
| Output filter | Regex tripwires for doses, stop-medicine advice, doctor claims, booking claims, invented phone numbers | `vsai/filters.py`, `vsai/patterns.py` | Built, tested |
| Evidence retrieval | Finds relevant evidence records and shows them to the model as labelled background notes | `vsai/retrieval.py`, `vsai/glossary.py` | Built; 49 records; English keyword matching plus a small Hindi/Hinglish glossary |
| Fixed messages | Pre-written emergency, crisis, blocked and unavailable replies | `vsai/canned.py` | Draft, unreviewed |

## Why not fine-tune a medical model now?
- **Facts do not become more reliable by fine-tuning.** A fine-tuned model can still be confidently wrong. Verified facts belong in the evidence base, where they can be traced, corrected and dated.
- **Fine-tuning needs a large, clinician-approved dataset first.** There are 42 unreviewed draft records. Training on unreviewed, AI-written medical text would teach the model our own mistakes ([ADR 0005](adr/0005-no-fine-tuning-yet.md)).
- **Safety must not live only inside a model.** The emergency layer and output filter are code so they can be tested, audited and cannot be argued with.

## When fine-tuning could make sense
Only after: (1) the retrieval-and-guardrails approach has been evaluated with a real model and failures are understood; (2) a large dataset has passed clinical and native-language review (`docs/CLINICAL_REVIEW_WORKFLOW.md`); (3) a measured gap remains that fine-tuning is expected to close, for example Indian-language fluency or refusal style; (4) legal review of training on this data and of the chosen model's terms. The dataset tooling, schemas and release gate in this repo are the groundwork for that step.

## Changing the model
Changing the model id, the prompt, the detector, the fixed messages or the filter patterns is a **safety change**: pull request, passing CI, a full run of [`tools/eval_live.py`](../tools/eval_live.py) against the exact model, reviewer sign-off, and a new approval record. Production mode enforces this by refusing to start when a signed-off file has changed ([DEPLOYMENT.md](DEPLOYMENT.md)).

## What would make the answers better today
In priority order: run the live evaluation and fix what fails; verify more India-specific sources (21 of 26 areas have none); get the review done; add native-reviewed fixed messages and detector patterns for more languages; then consider the fine-tuning question with real data.
