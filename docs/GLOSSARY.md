# Glossary

| Term | Meaning |
|---|---|
| **112** | India's single national emergency number (Ministry of Home Affairs ERSS). The assistant always leads with this for emergencies |
| **108** | Ambulance number used in many states; being integrated into 112 state by state. Never presented as universal |
| **14416 / Tele-MANAS** | Free, confidential national mental-health counselling helpline. A counselling line, not an emergency service |
| **ABDM / ABHA** | Ayushman Bharat Digital Mission; ABHA is the health ID. Integration is optional and not built |
| **ADR** | Architecture decision record: a short note explaining a design choice ([index](adr/README.md)) |
| **ASR / TTS** | Automatic speech recognition (voice to text) / text to speech |
| **CDSCO** | Central Drugs Standard Control Organisation, India's medical device and drug regulator |
| **DPDP Act / Rules** | India's Digital Personal Data Protection Act 2023 and Rules 2025 |
| **Evidence record** | One medical fact, paraphrased, with its source, location in the source, population, and review status |
| **Hard fail** | A reply that must never be shown (a dose, stop-medicine advice, claim to be a doctor, ...). One occurrence blocks release |
| **Hazard log** | List of ways the assistant could cause harm, with mitigations and tests ([risk/hazard_log.json](../risk/hazard_log.json)) |
| **Hinglish** | Hindi mixed with English, usually typed in Latin letters ("pet mein dard hai") |
| **ICMR / MoHFW / NCDC / NCVBDC / NHM** | Indian Council of Medical Research; Ministry of Health and Family Welfare; National Centre for Disease Control; National Centre for Vector Borne Diseases Control; National Health Mission |
| **ORS** | Oral rehydration solution for dehydration from diarrhoea |
| **Production / staging mode** | Staging is the labelled test mode (default). Production starts only with a valid, hash-bound clinician approval ([DEPLOYMENT.md](DEPLOYMENT.md)) |
| **RAG / retrieval** | Looking up relevant evidence and giving it to the model as background |
| **RMP** | Registered medical practitioner |
| **SaMD** | Software as a Medical Device (regulated software); see [REGULATORY_ROADMAP.md](REGULATORY_ROADMAP.md) |
| **Track A / Track B** | Regulatory paths: Track A, an information service outside device rules; Track B, a medical device |
| **Tripwire** | A simple check (like a regex) that catches obvious failures but does not prove safety |
| **Review packet** | The single HTML form a doctor completes ([review/CLINICAL_REVIEW_PACKET.html](review/CLINICAL_REVIEW_PACKET.html)) |
