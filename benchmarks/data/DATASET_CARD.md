# RF-PolicyBench v1 — Dataset Card

**Version:** rf-policybench-v1 | **Date:** 26 November 2026 | **Status:** development split frozen; heldout pending

## Summary

RF-PolicyBench is a synthetic fictional policy benchmark for evaluating structured proposal generation and deterministic decision evaluation in RuleFork. All families are independently authored fictional scenarios with no real customer data, scraped merchant policies or proprietary content.

## Splits

| Split | Families | Status |
|---|---|---|
| dev | 10 | Frozen; independently authored before model runs |
| heldout | 20 (planned) | BLOCKED; not yet authored |

## Categories

- **return_window** (4 dev): delivery/activation anchor ambiguity, tiered windows, exclusions
- **precedence** (3 dev): conflicting rule priority, explicit ordering, tier-at-purchase
- **entitlement** (3 dev): tiered discounts, free shipping eligibility, compound conditions

## Gold Annotation

Gold labels are `independently_authored_before_model`: written by the author before any model output was available. Single author (solo); no inter-annotator agreement is claimed. Labels encode boolean ALLOW/DENY/UNKNOWN eligibility outcomes, not monetary amounts.

## Limitations

- All families are fictional — not real merchant policies
- Single author — no independent annotator; no blinding guarantee for heldout until Phase 07
- Boolean domain only; discount amounts and other quantitative effects not modelled
- Heldout split not yet authored; Phase 07 evaluation deferred
- No real-customer accuracy claim
- License pending owner approval; not for public release without authorization

## Usage

Development families: prompt development, offline testing, mock provider regression. Do not tune on heldout. Do not use as production ground truth. See `SPLIT_MANIFEST.json` for file hashes and split boundaries.
