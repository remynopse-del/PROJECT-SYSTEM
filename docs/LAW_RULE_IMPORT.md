# LAW rule import and activation

PROJECT-SYSTEM treats LAW as a separate authoritative source. This adapter imports concise records with provenance; it does not import or copy the LAW codex itself.

## Record requirements

Each rule needs a stable identifier, concise summary, source identifier, exact source revision, and locator. Dependencies and exceptions are retained as separate fields. Store a paraphrase rather than large source passages.

## Activation policy

- `law_verified`: may activate only after human review, explicit approval, and conflict resolution.
- `game_design`: may activate only after human review and explicit approval.
- `book_canon`: reference material only; not an executable LAW rule.
- `inference`: reference material only until converted into an explicitly approved game-design decision.
- `unverified`: never executable.

Any unresolved conflict blocks activation. Approval before review is rejected. Unknown classifications and malformed imports fail closed.

## Current source boundary

The initial LAW bridge is based on the LAW Dungeon repository README and architecture documentation. The underlying LAW codex has not been exhaustively inventoried in this integration. Do not create detailed LAW rules from README descriptions or memory summaries alone. Populate records only after inspecting the exact authoritative LAW source and recording its revision and locator.

## API

Use `LawRuleRecord` for validated records and `load_rule_records` for JSON-array imports. `activation_allowed` is the deterministic gate; `activation_reason()` explains a rejection.
