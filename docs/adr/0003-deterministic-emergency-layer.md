# ADR 0003: Emergencies are answered by code before the model is called

Status: accepted (pending clinician review), 2026-12-24

## Context
A language model can be persuaded, confused, injected through forged history, or simply miss an emergency described in unusual words. Missing an emergency is the most severe hazard (H-01 in `risk/hazard_log.json`).

## Decision
Every message passes through a deterministic detector (`vsai/redflags.py`) before any model call. A hit returns a pre-written message (`vsai/canned.py`) and the model is never called. The detector deliberately over-escalates and ignores negation. A separate output filter and an always-visible 112 strip in the widget add independent layers.

## Consequences
Emergency handling is testable, fast, cheap and cannot be argued with. It will sometimes escalate unnecessarily, covers only English, Hindi and Hinglish, and misses unusual phrasing; the model prompt, the 112 strip and the evaluation suite are the other safeguards. Native-reviewed patterns are needed for more languages.
