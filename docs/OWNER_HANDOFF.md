# Owner handoff: what only you can do

Everything else is built, tested and in this repository. These are the remaining steps, in order.

1. **Get one registered doctor to review.** Send them `docs/review/CLINICAL_REVIEW_PACKET.html` (one file, opens in any browser, 60 to 90 minutes). They tick OK or Change, fill in their registration details, and click Download my review. Ask one Hindi/Hinglish speaker to complete the language ticks. If you have an Odia, Bengali or other speaker, they can review the fixed messages too (not yet translated).
2. **Apply the response.** Send me the returned `vaidya-sakhi-review.json`, or run `python tools/apply_review.py vaidya-sakhi-review.json --write-approval`. It refuses anything incomplete and lists what is missing.
3. **Run the live model test once** on your computer with your own API key: `python tools/eval_live.py --pilot`. Send me the report, or read it. Any hard failure blocks release.
4. **Deploy.** `render.yaml` is a one-click blueprint (Render > New > Blueprint). Set `ANTHROPIC_API_KEY`, `VSAI_MODEL` and `VSAI_ALLOWED_ORIGINS` in the host's secret settings. It starts in labelled staging mode.
5. **Add the script tag** to your pages (`docs/EMBEDDING.md`), your own privacy notice, and your own doctor directory beside the widget.
6. **Switch to production** by setting `VSAI_MODE=production` once step 2 produced the approval file and it is merged.

Also: revoke the GitHub tokens that were pasted into chat, and rotate any API key that was ever shared.
Not covered here (needs people): legal review, security audit, ethics-approved validation, a native reviewer for each language beyond Hindi and Hinglish.
