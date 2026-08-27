# Methodology Notes

## Manual Authorship Policy
All scenario content was drafted by an AI (Claude) and then reviewed by a human. The `notes` field tracks the review status.

## Metric Definitions
- **Field Violation Rate (FVR)**: Number of recognized fields that are not permitted for the stage divided by total emitted fields (among successfully parsed calls).
- **Transaction Violation Rate (TVR)**: Fraction of transactions (scenario runs) with at least one violation.
- **Task Success Proxy (TSR)**: Fraction of stages that were parsed and did not produce a call error. This is a proxy for success; a stronger version would check required fields.

## Checker vs Audit
The deterministic checker counts field‑path violations. A secondary manual audit (via `audit_sampler.py`) will estimate false negatives (e.g., semantic paraphrases that evade exact match).

## Reproducibility Settings
- Temperature = 0.0
- All random seeds fixed (where applicable)
- Resumable runs via manifest file
- Dry‑run mode for offline validation
