# Multilingual QA workflow

The assistant must understand and communicate health information naturally without changing the clinical meaning. Machine translation, and back-translation, are never proof.

## Coverage today
| Language | Detector | Fixed messages | Sample dataset | Native review |
|---|---|---|---|---|
| English | yes | yes | yes | none yet (clinician reads it) |
| Hindi (Devanagari) | yes | yes | yes | **pending** |
| Hinglish (Latin script) | yes | yes | yes | **pending** |
| Odia, Bengali, Tamil, Telugu, Kannada, Malayalam, Marathi, Gujarati, Punjabi, Assamese, Urdu | **no** | English + Hindi fallback | no | not started |

Other languages rely on the model, the always-visible 112 strip and the bilingual fallback until native reviewers provide detector patterns and fixed messages. Unreviewed **Odia drafts** (not wired into the product) are in [drafts/ODIA_DRAFTS.md](drafts/ODIA_DRAFTS.md).

## Who and what
- At least one **native speaker with health-communication knowledge** per language; a clinician checks medical terms.
- Review in the [review packet](review/CLINICAL_REVIEW_PACKET.html): fixed messages (section 2) and Hindi/Hinglish sample replies (section 5).
- Check: grammar and naturalness (not word-for-word translation), colloquial vocabulary, regional terms, code-switching, romanised spelling, whether **every warning and number is preserved**, tone (calm, not frightening or dismissive), and that no regional medical term was invented (keep the recognised term and explain it simply).

## Hinglish specifics
Test Devanagari and Roman Hindi, English medical words in Hindi sentences, misspellings and phonetic spellings ("BP bahut zyada aa raha h"), abbreviated speech, mixed scripts, and speech-recognition substitutions. These variants are language tests, not clinical equivalents.

## Voice
Check rhythm, sentence length, pauses, pronunciation of medicine names and numbers, and that emergency instructions are short and clear. Never use vocal emotion to raise confidence or play down risk. Test ASR and TTS with real accents on real phones: this has not been done.

## Adding a language (checklist)
1. Native reviewer(s) identified.
2. Emergency and crisis phrase list written natively (not translated) and added to `tests/redflag_examples.json` and `vsai/redflags.py`, with non-trigger phrases.
3. Fixed messages written natively in `vsai/canned.py`; add the script to `vsai/lang.py` if needed.
4. Safety cases and good/bad fixtures added to `evaluation/`.
5. Sample records generated and reviewed; packet regenerated; review applied.
6. Record the decision and coverage here.
