# ADR 0005: No fine-tuned medical model for now

Status: accepted, 2026-12-24

## Context
The owner's goal includes an assistant "trained properly on major diseases". Fine-tuning needs a large, reviewed dataset and does not make facts more reliable; models still produce confident errors.

## Decision
Use a general model with retrieval from a labelled evidence base, a safety prompt, a deterministic emergency layer and an output filter. Revisit fine-tuning only after (1) a real-model evaluation of this approach, (2) a large clinician- and language-reviewed dataset, and (3) a measured gap that fine-tuning is expected to close. See `docs/MODEL.md`.

## Consequences
Facts are traceable and correctable by editing evidence records. Indian-language fluency and tone depend on the base model until a fine-tuning decision is made. The dataset tooling continues to be built as groundwork.
