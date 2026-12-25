# Licensing status

**No license has been chosen.** Until the owner adds one, the default legal position applies: the code, documents and data in this public repository are *All rights reserved* by the owner. People can read and fork it on GitHub as GitHub's terms allow, but they have no permission to reuse, modify or redistribute it.

This is a decision for the owner (and ideally a lawyer). Nothing here is legal advice.

## Things to decide
1. **Code** (`vsai/`, `widget/`, `tools/`, `tests/`): permissive options such as Apache-2.0 or MIT, or a copyleft licence. Apache-2.0 adds an explicit patent grant and a clear warranty disclaimer, which matters for health software.
2. **Documents and data** (`docs/`, `prompts/`, `data/`, `sources/`, `risk/`): a separate content licence, for example CC BY 4.0, or keep private until reviewed. The draft dataset is **unreviewed medical content written by AI**; consider not licensing it for reuse until it has been clinically reviewed.
3. **Third-party source terms.** Evidence records quote nothing at length. They store short paraphrases and locators so the project does not copy WHO, MoHFW or other sources wholesale. The registry field `license_or_usage_terms` is `unknown` for every source; the permissions pages have not been reviewed. Do not redistribute source text.
4. **Disclaimers and liability.** Whatever licence is chosen, keep the medical disclaimer in the README and the staging/production gating. Obtain advice on liability, insurance and product claims before any public deployment ([REGULATORY_ROADMAP.md](REGULATORY_ROADMAP.md)).
5. **AI provider terms.** The model provider's terms govern what may be sent to the API and how outputs may be used. Check them before real use.

## How to apply a licence once chosen
Add a `LICENSE` file at the repository root (GitHub then detects it), update the badge in the README, and add a note here. Record the decision as an ADR.
