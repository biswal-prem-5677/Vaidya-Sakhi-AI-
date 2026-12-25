# ADR 0006: Emergency messages bypass the model rate limit

Status: accepted, 2026-12-24

## Context
Rate limiting is per client IP. Many real users share an IP (hospital Wi-Fi, mobile carrier NAT). Real-browser tests also exposed that one shared limit blocked replies. A rate limit that stops someone from getting the 112 message is unacceptable.

## Decision
Messages the deterministic detector flags as emergency or crisis are answered without the model and use a separate, much higher per-IP limit (`VSAI_RATE_FAST_PER_MIN`, default 300). Only model-answered messages use `VSAI_RATE_PER_MIN` (default 20).

## Consequences
An exhausted model limit cannot block an emergency message. The fast path is cheap, so abuse is bounded by its own limit. Operators behind shared IPs may need to raise the model limit.
