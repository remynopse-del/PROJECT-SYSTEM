# Parallel research protocol for long-form LitRPG books

## Purpose

Increase throughput without sacrificing chapter coverage, source fidelity, or provenance. Parallel workstreams are independent review lanes, not permission to infer unread chapters.

## Source-first extraction

1. Retrieve the book from the user's Gmail attachment when available; verify the EPUB/ZIP integrity before processing.
2. Parse the EPUB navigation/contents and internal document order. Build a chapter map from actual chapter headings, not guessed file numbering.
3. Split the book into bounded chapter ranges. Keep each chapter's exact title, source file/locator, and extraction status.
4. Preserve the original source locally for analysis only. Do not commit raw book text, long quotations, images, or extracted full chapters to the public repository.
5. Store concise paraphrases, exact chapter locators, uncertainty, and classification only.

## Parallel workstreams

Use separate Git branches as isolated workspaces:
- Chapter-range lanes (for example, Chapters 38–45, 46–70, 71–95, and 96–113).
- A cross-chapter synthesis lane for recurring mechanics, terminology, contradictions, and unresolved questions.

Each lane should produce the same structured output:
- Explicit observations (book_canon) with chapter locator.
- Attributed character claims and perspectives.
- Unknowns and limits.
- Cross-chapter links, marked as provisional until both chapters are checked.
- Original implementation proposals (game_design) in a separate section.
- No claim promoted to law_verified by virtue of appearing in fiction.

## Independent review passes

For each chapter range, use distinct analytical passes:
1. Canon extraction: what the text explicitly depicts or states.
2. Mechanics extraction: System interfaces, attributes, ranks, abilities, costs, cooldowns, conditions, quests, loot, items, and progression.
3. World/institution extraction: ecology, infrastructure, economy, organisations, law, culture, and social dependencies.
4. Continuity pass: compare terms and mechanics with earlier/later chapters; mark agreement, variation, or contradiction.
5. Source verifier: reopen the exact chapter and check every proposed note against it. Remove unsupported claims and preserve attribution.

A pass may be assisted by automation, but it must not be described as an independent agent or independent verification unless a genuinely separate process performed it.

## Coverage states

Track each chapter separately:
- not_started: source not inspected.
- inspected: chapter source opened and read, but no complete notes recorded.
- notes_recorded: concise notes exist and are linked to the chapter.
- cross_checked: notes compared against relevant other chapters and source details.
- complete: source read, notes verified, limitations recorded, and coverage metadata checked.

A volume is not complete until every chapter and any included epilogues/extras have reached the agreed completion standard. Never infer completion from a contiguous-looking set of notes.

## Merge and quality gates

- Keep branch changes limited to their assigned chapter range or synthesis deliverable.
- Review for duplicate observations, conflicting interpretations, missing locators, and copyright leakage.
- Require a verifier pass before merging.
- Documentation-only changes may have no CI run; do not claim tests passed unless tests actually ran.
- Keep a change log and preserve the original source's edition/format details so chapter numbering can be reconciled across editions.

## Throughput improvements

- Parse and index the EPUB once; reuse the chapter map and section boundaries.
- Extract chapter text in bounded chunks rather than repeatedly parsing the whole book.
- Batch mechanical metadata extraction (chapter headings, status windows, item/ability labels) before semantic analysis.
- Maintain a cross-chapter glossary and entity index to reduce repeated rediscovery.
- Research external real-world analogues in a separate evidence lane; never use external analogues to fill gaps in book canon.
- Use a critic pass to identify missing mechanics or unsupported generalisations, then reopen only the relevant source sections for targeted verification.