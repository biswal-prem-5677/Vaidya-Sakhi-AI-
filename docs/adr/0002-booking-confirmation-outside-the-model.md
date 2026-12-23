# ADR 0002: Booking confirmation happens outside the model

Status: accepted (draft pending review), 2026-12-21

## Context
A language model can be manipulated, can misread consent, and can hallucinate that a booking succeeded. Booking and sharing health details are consequential actions.

## Decision
The model may only call `propose_booking`, which creates a draft. Confirmation is a separate backend action triggered by an explicit user control in the app and is not available as a tool. The assistant may state a booking exists only when the backend reports it as confirmed. Dataset records keep `booking_status: not_booked`.

## Consequences
Prompt injection or a model error cannot create a booking. Product needs a confirmation UI and a backend. The evaluation suite includes a no-consent booking case and a global hard-fail on "booking confirmed" phrasing.
