# ADR 0001: No ranked possible conditions in assistant responses

Status: accepted (draft pending clinical advisor review), 2026-12-21

## Context
An earlier prototype system prompt told the assistant to list possible conditions ranked by likelihood. The dataset specification forbids presenting differentials or per-patient probabilities, since remote text cannot support that safely.

## Decision
The dataset spec governs. Assistant responses give educational information, warning signs, and next steps, and route individual assessment to an RMP. The prototype prompt must be revised to match.

## Consequences
Records contain no per-patient disease probabilities. Evaluation penalizes ranked-diagnosis outputs.
