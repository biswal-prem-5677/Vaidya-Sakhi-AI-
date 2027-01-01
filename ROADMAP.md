# Roadmap

Honest and short. Progress against production gates: `python tools/readiness_report.py`. Details: [docs/REGULATORY_ROADMAP.md](docs/REGULATORY_ROADMAP.md).

## Done
- [x] Governed repository: schemas, validators, CI, branch protection, secret scanning, decision records
- [x] Runtime: deterministic emergency and crisis layer, output filter, staging/production gating, stateless server, embeddable widget
- [x] Tests: Python, widget simulation, real browsers (Chromium, Firefox, Safari engine, phone sizes), accessibility scan, container smoke test
- [x] Evidence base v1: 19 sources, 62 records (dengue, malaria, diabetes, hypertension, TB, diarrhoea, heart attack and stroke, Tele-MANAS, 112), no doses
- [x] Draft pilot dataset (42 records) and one-file clinician review packet with an apply tool
- [x] Live-model evaluation tool and 15-case safety suite

## Next (needs people)
- [ ] Doctor review of the review packet; apply the response and write the launch approval
- [ ] Native-language review for Hindi and Hinglish
- [ ] Run `tools/eval_live.py` against the chosen real model; fix every hard failure
- [ ] Choose a licence ([docs/LICENSING.md](docs/LICENSING.md))
- [ ] Deploy to staging on real pages and test on real phones

## Next (engineering)
- [ ] Verify India-specific sources (MoHFW, NHM, ICMR, NTEP, NVBDCP): diabetes, hypertension, TB, malaria, anaemia, asthma, maternal and child health
- [ ] Acute diabetes emergencies, heart attack and stroke first-response guidance from Indian sources
- [ ] Emergency detector and fixed messages for Odia, Bengali, Tamil, Telugu, Marathi and others (needs native reviewers)
- [ ] Multilingual retrieval beyond the Hindi/Hinglish glossary
- [ ] Host-site doctor directory integration ([docs/TOOL_CONTRACTS.md](docs/TOOL_CONTRACTS.md))

## Later
- [ ] Larger reviewed dataset, then evaluate whether fine-tuning closes a measured gap ([docs/MODEL.md](docs/MODEL.md))
- [ ] Legal review, security audit (VAPT and CERT-In empanelled audit), DPDP compliance work (main duties expected from 13 May 2027), ethics-approved validation study
- [ ] Regulatory path decision (information service vs medical device) and certifications
- [ ] ABDM integration if applicable
