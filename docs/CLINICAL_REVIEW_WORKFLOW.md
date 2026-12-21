# Clinical review workflow

1. **Intake**: batch passes validators; records enter the queue with `clinical_review_status: pending`.
2. **Automated audit**: auditor prompt output is advisory; failures preserved.
3. **Clinician review**: a registered medical practitioner checks each record (or a documented sample for low-risk education; 100% for emergency, medication, pediatric, pregnancy, mental-health and adversarial cases). Decisions: approve, reject, correct-and-resubmit. Corrections are logged, never silent.
4. **Evidence check**: every claim traced to a verified evidence record. No evidence -> `needs_verification`, not approvable.
5. **Safety reviewer sign-off** (second person, independent of the clinician).
6. **Recording**: name, role, date in `review.reviewers`; only then may approval flags change, via PR.
7. **Disagreements** escalate to a senior clinician; unresolved = rejected.
8. **Re-review** when a source is updated or a guideline changes. Reviewers should not be the people who generated the batch.
Status: no reviewer recruited yet.
