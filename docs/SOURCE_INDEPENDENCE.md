# Source independence and evidence-chain review

Multiple publications are not necessarily multiple independent sources. A group of articles may all repeat one original witness, press release, paper, or news report.

## Origin identifiers

When registering sources, optionally assign the same `--origin-id` to items that derive from the same original evidence chain:

```bash
project-system add-source --title "Original report" --url "https://example.org/original" --origin-id "case-42"
project-system add-source --title "Article repeating the report" --url "https://example.net/repost" --origin-id "case-42"
```

Sources with the same origin identifier count as one independent support chain in the review summary. Sources without an origin identifier are provisionally treated as separate; this is not proof of independence and should be corrected during human review.

## Review a claim

```bash
project-system review-claim --claim-id YOUR_CLAIM_ID
```

The report lists linked sources, total supporting links, estimated independent support chains, contradicting links, and review prompts.

This is a conservative bookkeeping aid, not an automated assessment of source credibility or truth. Human reviewers must inspect original citations, shared witnesses, common datasets, institutional dependencies, and copied reporting before treating sources as independent.
