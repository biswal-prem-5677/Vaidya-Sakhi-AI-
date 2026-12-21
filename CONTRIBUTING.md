# Contributing

1. Work on a branch; open a PR into `main`. No direct pushes to `main`.
2. Run `python tools/validate_records.py` on any data you touch. CI must pass.
3. Schema, taxonomy, prompt, or safety-policy changes require: CHANGELOG entry, version bump, and an ADR in `docs/adr/` for design decisions.
4. Clinical content needs a named clinical reviewer. Language content needs a native-language reviewer. Record both in the `review` block.
5. Never fabricate sources. Unverifiable means `needs_verification: true`.
6. Never set `approved_for_training` or `approved_for_evaluation` to `true` in a PR unless the review block documents who approved and when.
7. Do not commit secrets or real patient data.
