# Human evidence review protocol

Automated checks are prompts for reviewers, not an oracle and not a replacement for judgement.

## Review checklist

- Is the claim atomic, precise, and limited to what the evidence can support?
- Is each source accurately represented and accessible under its terms?
- Are sources genuinely independent, or do they repeat the same original report?
- Are contrary sources included and addressed?
- Is the distinction between a report and its proposed explanation explicit?
- Is the classification appropriate to the claim's scope?
- Is confidence rationale written and uncertainty preserved?
- Has a human reviewer approved any promotion to `verified`?

The prototype's `inspect_claim` function flags common review needs. It does not infer truth, calculate an authoritative confidence score, or automatically change a claim's classification.

## Special caution

For paranormal, UAP, religious, historical, and extraordinary claims, record the existence of a report separately from the proposed cause. Absence of an explanation is not proof of any particular alternative.
