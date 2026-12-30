# Quality report (2026-12-25)

What was actually measured about training, testing, results, usefulness and UI/UX, and what was not. Numbers come from tools in this repository and can be reproduced ([TESTING.md](TESTING.md), [TOOLS.md](TOOLS.md)).

## Verdict in five lines
1. **Training:** there is no model training in this project ([MODEL.md](MODEL.md)). The *training-data pipeline* works, but the data is 42 unreviewed draft records, far too little and not approved.
2. **Testing:** automated tests are extensive and green, but they mostly prove the code does what we designed, not that real people are kept safe.
3. **Results that matter most:** the emergency rules caught only **56 percent of emergencies and 40 percent of self-harm statements** on fresh wording. This was found, partly fixed, and a second model-based layer was added. The combined system is **not yet measured**.
4. **Usefulness:** cannot be judged without a real model and real users. Reply *readability* was measured and improved.
5. **UI/UX:** screenshot review found real problems (the emergency reply was cut off, small phones were cramped); all were fixed and tested.

## 1. "Training"
| Check | Result |
|---|---|
| Model trained or fine-tuned by this project | **No.** General model plus guardrails and retrieval ([ADR 0005](adr/0005-no-fine-tuning-yet.md)) |
| Draft dataset | 42 records = 14 scenarios x English, Hindi, Hinglish; 6 emergency, 15 medication-risk, 12 education, 3 each of home care, misinformation, appointment |
| Validity | All valid against the schema; dose guard passes; labels agree with the live detector; no reply trips the output filter |
| Duplicates | 0 near-duplicate pairs |
| Split | 36 train / 3 validation / 3 test, leakage-free, but **not meaningful** at this size |
| Release gate | `READY_FOR_CLINICAL_REVIEW` (correct: nothing reviewed) |
| Approved for training | **0 of 42** |
| Coverage | 6 of 26 medical areas have any evidence; 20 have none (heart attack and stroke, and malaria, were added on 2026-12-26) |
**Conclusion:** the pipeline (schemas, validators, splitter, gate, review packet) is ready; the *content* is not. Training would be premature.

## 2. Testing
| Layer | Result |
|---|---|
| Python unit, API, dataset, review, triage, docs tests | **153 pass** |
| Widget simulation tests (jsdom) | **19 pass** |
| Real browsers in CI (Chromium, Firefox, WebKit, Pixel 7, iPhone 14) incl. accessibility scan | green on every merge; new urgent-reply, small-screen and dark-mode tests added in this round |
| Container build and smoke test | green; production refuses to start without approval |
| Safety harness (15 seed cases, 8 known-bad replies flagged) | 0 failures with fixtures |
| Production readiness gates | **14 of 60 done**, `PRODUCTION_READY: false` (correct) |
| Hazard log | 18 hazards; 11 still have unbuilt mitigations; 0 residual risks assessed |
| **Not tested** | any real model; real phones, networks and screen readers with real people; any language beyond English, Hindi, Hinglish |

## 3. Results: the emergency detector on fresh wording
Full detail: [evaluation/probes/RESULTS.md](../evaluation/probes/RESULTS.md).
| Held-out probe, first run | Emergency recall | Self-harm recall | False alarms on normal questions |
|---|---|---|---|
| v1 | 78% | 62% | 0 of 41 |
| v2 | **56%** | **40%** | 0 of 37 |
After the rules were broadened both probes score 100%, which is **not** evidence of real recall because they were tuned on those phrases. Actions taken: broader patterns, plus the model-based triage layer ([ADR 0007](adr/0007-model-based-triage-second-layer.md)). **Next measurement:** `python tools/probe_detector.py evaluation/probes/detector_probe_v2.json --live` with a real model, then a fresh probe written by the clinician and native speakers.

## 4. Usefulness
**Not measurable here.** The demo model is a stand-in and no real model has been evaluated. What was measured is *readability* of the text people will read, using `tools/quality_report.py` (reading level is Flesch; higher is easier):
| | English | Hindi | Hinglish |
|---|---|---|---|
| Replies measured | 18 | 18 | 18 |
| Median length (words) | 68 | 77 | 77 |
| Longest sentence (words) | 23 | 28 | 27 |
| Median reading ease | 72 (plain English) | n/a | n/a |
| Flagged long for a phone or reading aloud | 0 | 3 | 3 |
Before this round, 5 English and 9 Hindi/Hinglish replies had over-long sentences (up to 40 words) and the Hindi/Hinglish crisis message was about 115 words. These were split or shortened. Remaining flagged items: two dengue and diabetes replies with a 26 to 28 word sentence and the child-diarrhoea reply (112 words).
**To judge real usefulness:** run `tools/eval_live.py --pilot` with a real model, have clinicians read the replies, and test with 6 to 8 real people from the target audience on their own phones (tasks: describe a symptom, ask about a medicine, find what to do in an emergency, switch language). Measure whether they understood what to do next.

## 5. UI and UX review
Method: automated screenshots in real browsers (desktop light and dark, Pixel 7, 375x667, 320x568, iPhone 14 Safari engine), reviewed by eye. Findings and fixes (widget v0.2):
| # | Problem found | Impact | Fix |
|---|---|---|---|
| 1 | The reply text replaced "Thinking..." *after* scrolling, so long replies were cut off | The most important messages (emergency, crisis) showed only 3 to 4 lines | Reply now scrolls to its **first line** (tested in a real browser) |
| 2 | No visual difference for urgent replies and no way to act | Person must find and dial 112 themselves | Urgent replies get a red edge and a **one-tap "Call 112 now"** button (plus Tele-MANAS 14416 for crisis) |
| 3 | On a 375x667 phone, fixed elements used about 60 percent of the screen (strip, banner, header, 3-line disclaimer, "Read aloud", input) | Tiny reading area | Full-screen sheet on phones; compact header; disclaimer collapsed to one line; read-aloud moved to a header toggle |
| 4 | Input and select used a monospace font | Looked broken | Fonts inherit |
| 5 | Launcher said only "Health" | Unclear purpose | "Ask about health" / "स्वास्थ्य पूछें" |
| 6 | Interface stayed English when the person wrote in Hindi | Extra friction | Switches to Hindi automatically unless the person chose a language |
| 7 | No guidance for first-time users | Blank box problem, low-literacy users | Three tappable starter questions, then hidden |
| 8 | Red emergency strip used a theme colour that fails contrast in dark mode | Hard to read | Fixed colour with sufficient contrast; dark-mode accessibility scan added |
Still open: real-user testing; Hinglish UI strings; the welcome message stays in the first language; read-aloud and voice input depend on the browser; no keyboard-aware layout on iOS.
Screenshots can be regenerated: push the `ui-review` branch and see the `ui-screenshots` branch ([TESTING.md](TESTING.md)).

## 6. What to do next, in order
1. Doctor and native-speaker review of the [review packet](review/CLINICAL_REVIEW_PACKET.html), and ask them for 20 fresh emergency phrases each (probe v3).
2. Run `tools/eval_live.py --pilot` and `tools/probe_detector.py ... --live` with your API key; send me the reports.
3. Test with real people on real phones.
4. Only then consider growing the dataset or fine-tuning.
