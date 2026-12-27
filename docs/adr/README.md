# Architecture decision records

Short notes recording why a design choice was made. Add a new one (copy the latest) whenever a safety, privacy, regulatory or architecture decision changes. Status values: proposed, accepted, superseded.

| # | Decision | Status |
|---|---|---|
| [0001](0001-supersede-ranked-possibilities.md) | No ranked possible conditions in assistant replies | accepted (pending clinician review) |
| [0002](0002-booking-confirmation-outside-the-model.md) | Booking confirmation happens outside the model | accepted (pending review) |
| [0003](0003-deterministic-emergency-layer.md) | Emergencies are answered by code before the model is called | accepted (pending review) |
| [0004](0004-hash-bound-launch-approval.md) | Production requires a hash-bound clinician approval record | accepted |
| [0005](0005-no-fine-tuning-yet.md) | No fine-tuned medical model for now | accepted |
| [0006](0006-emergency-messages-bypass-model-rate-limit.md) | Emergency messages bypass the model rate limit | accepted |
| [0007](0007-model-based-triage-second-layer.md) | Model-based triage as a second emergency layer | accepted (pending measurement) |
