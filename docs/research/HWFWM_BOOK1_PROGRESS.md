# HWFWM Book 1 — research coverage ledger

**Book:** He Who Fights with Monsters, Book 1  
**Chapter count:** 113 numbered chapters in the recovered EPUB.  
**Sequential chapter-note coverage:** Chapters 1–113 now have research records in the repository. Chapters 1–16 were added from the recovered Book 1 EPUB in PRs #54–#57; Chapters 17–25 are covered by the combined note; Chapters 26–113 have individual chapter notes.  
**Status:** Note coverage is complete for the numbered chapters, but the book is not yet fully reconciled. Cross-chapter consistency, source locator verification for earlier notes, and relevant interludes/appendices still require an audit.  
**Source handling:** Notes are paraphrases with EPUB spine locators. No raw chapter prose is committed.

## Coverage status

| Chapters | Current record | Status |
|---|---|---|
| 1–4 | PR #54 | Merged; newly reviewed from EPUB |
| 5–8 | PR #55 | Merged; newly reviewed from EPUB |
| 9–12 | PR #56 | Merged; newly reviewed from EPUB |
| 13–16 | PR #57 | Merged; newly reviewed from EPUB |
| 17–25 | `HWFWM_BOOK1_CHAPTERS_17_25.md` | Merged; combined chapter notes require per-chapter locator audit |
| 26–28 | Individual chapter notes | Merged |
| 29–37 | Individual chapter notes through PRs #34–#40 | Merged |
| 38–45 | Individual chapter notes through PR #53 | Merged |
| 46–113 | Individual chapter notes through PR #50 | Merged |

## Reconciliation rules

- A note file is not sufficient proof of full reconciliation. Each chapter must be checked against the source and have a stable locator.
- Verify every EPUB spine locator, chapter boundary and any interlude or appendix.
- Chapter observations, attributed character statements, inferences and original implementation ideas must remain separate.
- Record contradictions with both source locators; do not silently reconcile them.
- A volume is complete only after all numbered chapters and relevant interludes/appendices have been checked and the knowledge graph has been reconciled.

## Known source inventory

- The recovered Book 1 EPUB is available from Gmail and was used for the sequential Chapter 1–16 pass.
- The current Gmail search reconfirmed a separate attachment batch containing Books 5, 7, 8 and 9.
- Earlier project records report that Books 1–9 were recovered in a prior pass, but current Gmail search results did not surface Books 2–4 or 6. Recheck alternate names and formats before treating those volumes as unavailable.
- Targeted Gmail searches did not locate Books 10–12. This is an inventory gap, not evidence that those volumes do not exist.
- Some older uploads in the ChatGPT workspace have expired. Prefer the Gmail source copies; request a fresh upload only if a required volume cannot be recovered.

## Next actions

1. Audit all 113 chapter notes against the EPUB, starting with the older combined Chapters 17–25 record and checking every source locator.
2. Reconcile contradictions, repeated mechanics, exceptions and chronology across the volume.
3. Identify and review relevant interludes, appendices and any material not represented by the numbered chapter sequence.
4. Recheck Gmail for Books 2–4 and 6, then 10–12, using alternate filenames and formats.
5. Begin Book 2 only when its source file is verified; continue sequentially by volume.
6. Maintain separate states for recovered, indexed, read, reviewed and reconciled volumes.
