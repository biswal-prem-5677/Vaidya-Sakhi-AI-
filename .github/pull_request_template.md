## What and why


## Checklist
- [ ] No doses, secrets or personal data added
- [ ] Medical facts have a registered source I opened; unverified items are marked `needs_verification`
- [ ] I did **not** edit approval flags, review statuses or `approvals/` by hand
- [ ] Tests added or updated; ran `python -m pytest tests -q --ignore=tests/widget --ignore=tests/e2e`, `node --test` in `tests/widget`, `python tools/check_docs.py`
- [ ] Docs updated, new docs linked from `docs/README.md`, entry added to `CHANGELOG.md`
- [ ] If I touched a safety-critical file (prompt, safety policy, fixed messages, detector, patterns, evaluation cases, hazard log, evidence, pilot batch): I ran `python tools/build_review_packet.py` and committed the regenerated packet
- [ ] If this changes a safety, privacy or architecture decision: I added an ADR

## Safety impact
<!-- Which hazards (risk/hazard_log.json) does this touch? Could it delay an emergency, allow a dose or medicine instruction, or weaken privacy? -->
