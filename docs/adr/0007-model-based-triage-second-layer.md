# ADR 0007: Model-based triage as a second emergency layer

Status: accepted (pending clinician review and real-model measurement), 2026-12-25

## Context
Held-out probes showed the rule-based detector caught only 56 percent of emergencies and 40 percent of self-harm statements written in fresh wording (`evaluation/probes/RESULTS.md`), and it has no rules for languages beyond English, Hindi and Hinglish. Fixing individual misses does not generalise.

## Decision
When the rules do not fire, a short, separate model call classifies the message as emergency, crisis, or neither (`vsai/triage.py`). Either layer firing returns the fixed 112 or crisis message and the main model is not called. The classifier gets the message as untrusted data, outputs JSON only, is biased to answer true when unsure, and fails open (never blocks service) on error. It is on by default and can be disabled with `VSAI_TRIAGE=off`; a smaller model can be chosen with `VSAI_TRIAGE_MODEL`.

## Consequences
Better coverage of natural phrasing and of every language the model reads, at the cost of one extra call per message (latency and money). A model can be fooled or wrong, so it adds to the rules and never replaces them, and the 112 strip stays on screen. Real accuracy is unknown until measured with a real model (`tools/probe_detector.py --live`). It may over-escalate on educational questions.
