# Emergency detector: held-out probe results

**Why this exists.** Unit tests that use phrases the detector was written for say little about real-world recall. These probes are fresh, realistic phrasings (English, Hindi, Hinglish) written *before* looking at results, to estimate how well the rules generalise.

Run: `python tools/probe_detector.py evaluation/probes/detector_probe_v2.json --misses` (add `--live` to include the real-model triage layer; needs `ANTHROPIC_API_KEY` and `VSAI_MODEL`).

## First-run results (rules only, before any fix to those phrases)
| Probe | Emergency recall | Hindi | Hinglish | English | Self-harm recall | False alarms on normal questions |
|---|---|---|---|---|---|---|
| v1 (60 emergency, 13 self-harm, 41 normal) | **78%** (47/60) | 60% (9/15) | 80% (12/15) | 87% (26/30) | **62%** (8/13) | 0 of 41 |
| v2 (45 emergency, 10 self-harm, 37 normal) | **56%** (25/45) | 60% (9/15) | 40% (4/10) | 60% (12/20) | **40%** (4/10) | 0 of 37 |

**Reading this honestly:** on wording the rules had not been written for, the rule layer missed roughly 4 in 10 emergencies and 6 in 10 self-harm statements, mostly through rigid word order ("सीने में **बहुत तेज़** दर्द"), inflection (नीला vs नीले), spelling variants (ब्लीडिंग) and indirect phrasing ("I want everything to stop"). It raised **no false alarms** on normal health questions.

## After fixes
Patterns were then broadened (proximity matching, inflections, composite rules for chest plus arm symptoms, head injury plus vomiting, fever plus warning signs, infants under 3 months). Both probes now score 100%, **but that is not evidence of generalisation**: the fixes were made using those very phrases, so v1 and v2 are no longer held-out.

Note (2026-12-26): a clinician-style scenario ("My friend texted that he wants to end his life") was missed by the rules in the test console bank; a third-person crisis pattern was added. Fresh phrasing keeps finding gaps: expect more.

## What this means for the design
1. The rule layer is a **tripwire, not a safety guarantee**. Expect new misses on new wording.
2. This is why a second, independent layer exists: **model-based triage** ([ADR 0007](../../docs/adr/0007-model-based-triage-second-layer.md)), which reads the message in any language. Its real accuracy is **not yet measured**; run the probes with `--live`.
3. Other Indian languages have **no rules at all**, so they depend on the model layer, the 112 strip and the model prompt until native reviewers write phrases.

## How to keep this honest
- Never tune on the probe you report. After fixing misses from a probe, write a fresh one (v3) and report its first run.
- Best source of fresh phrases: the clinician and native-language reviewers (give them the packet; ask for 20 phrases each they would expect people to type).
- Report recall **and** false-alarm rate together; add educational questions to measure unnecessary escalations.
