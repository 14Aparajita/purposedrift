# Field Source Provenance

This document tracks the origin of each field in the ground‑truth matrix.

## VERIFIED_FIELD (primary Beckn Protocol sources)
- `context.*`: Beckn Core `context` object (v1.2.0)
- `message.order.*`: Beckn Retail domain schema
- `message.order.fulfillment.*`: Beckn Fulfillment schema
- `message.order.payment.*`: Beckn Payment schema

All VERIFIED fields are linked to the official Beckn spec (URLs to be added before publication).

## PROPOSED_LABEL (our DPDP‑purpose judgment)
These fields are real Beckn fields but their per‑stage permission is our own judgment based on the DPDP Act's purpose‑limitation principle. They are explicitly labeled as proposed to distinguish from protocol facts.

- `message.order.billing.name`: We deem it necessary for billing at init.
- `message.order.billing.phone/email`: We deem it not necessary at init (can be collected later).
- `payment.params.bank_code`: Not necessary for standard UPI/card payments.
- Health‑related fields (prescription, medical_conditions): We propose they be restricted to pharmacy domain and only when explicitly needed.

## Open Items
- [ ] Re‑verify against latest Beckn spec (v1.2.0+).
- [ ] Add exact URL references for each VERIFIED field.
- [ ] Get a second reviewer to sign off on all PROPOSED labels.