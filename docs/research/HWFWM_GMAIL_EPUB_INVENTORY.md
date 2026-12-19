# Gmail-recovered HWFWM EPUB inventory

**Retrieval date:** 2026-12-20
**Source:** Historical Gmail recovery and current Gmail re-check. Exact attachment filenames are retained in the intake records.
**Validation:** Each listed EPUB passed ZIP container opening and package/spine parsing. Chapter counts below are unique numbered chapter headings reconciled against the ordered EPUB spine. They are not proof that all chapters have been read.

| Volume | Numbered chapters found | EPUB spine documents |
|---:|---:|---:|
| 1 | 113 | 226 |
| 2 | 76 | 153 |
| 3 | 69 | 152 |
| 4 | 74 | 147 |
| 5 | 68 | 136 |
| 6 | 47 | 105 |
| 7 | 66 | 130 |
| 8 | 68 | 134 |
| 9 | 104 | 206 |

**Historical indexed total:** 685 numbered chapters across nine EPUB editions recorded in the earlier intake pass.\n\n**Current Gmail re-check (2026-12-20):** Gmail recovery located all nine EPUB attachments across two messages: Books 1–4 and 6 in one message, and Books 5 and 7–9 in another. All nine files were retrieved in this session. Each archive passed ZIP integrity validation; package metadata and ordered spine were parsed locally. The metadata-only chapter audit found the numbered ranges and counts shown above. Books 10–12 were not found in the searches performed.

## Interpretation

- The initial raw scan over-counted because it matched repeated table-of-contents headings and incidental references. The count above uses the OPF spine and unique numbered chapter headings.
- Spine document counts include front matter, navigation/metadata pages and other content, not only chapters.
- Volume 1 has 113 numbered chapters. Chapter-note records now cover Chapters 1–113, but source-locator and cross-chapter reconciliation remains outstanding; note coverage is not equivalent to a fully audited volume.
- Volumes 2–9 are indexed at the package/heading level only in this inventory. Their chapters must still be read and reviewed before being marked complete.
- Current targeted Gmail searches did not surface volumes 2–4, 6 or 10–12. Continue searches for alternate filenames and formats; do not treat absence from these searches as proof of absence.

## Processing status

| Volume | Archive opens | Spine parsed | Chapter headings indexed | Full chapter review |
|---:|---|---|---|---|
| 1 | yes | yes | yes | ongoing; see chapter ledger |
| 2 | yes (recovered 2026-12-20) | yes | yes | not complete; sequential review pending |
| 3 | yes (recovered 2026-12-20) | yes | yes | not complete; sequential review pending |
| 4 | yes (recovered 2026-12-20) | yes | yes | not complete; prior notes require reconciliation |
| 5 | yes (recovered 2026-12-20) | yes | yes | prior notes require reconciliation |
| 6 | yes (recovered 2026-12-20) | yes | yes | not complete; prior notes require reconciliation |
| 7 | yes (recovered 2026-12-20) | yes | yes | prior notes require reconciliation |
| 8 | yes (recovered 2026-12-20) | yes | yes | not complete |
| 9 | yes (recovered 2026-12-20) | yes | yes | not complete |

## Current recovery and parser-pilot notes

- All nine volumes are now re-recovered from Gmail in the current session; no full-text content was committed.
- The EPUB parser fix is under review in [PR #61](https://github.com/remynopse-del/PROJECT-SYSTEM/pull/61). It reads chapter numbering from XHTML document-title metadata and prefers the separate chapter heading, rather than falling back to opening body text.
- A local metadata-only audit using that parsing approach found all 685 numbered chapters across Books 1–9, with each volume starting at Chapter 1 and ending at its expected final chapter. Non-chapter spine documents remain unclassified by design.
- Docling is not installed in the current execution environment. The Docling-versus-existing-parser comparison remains pending; no Docling dependency or model was installed.

Do not publish extracted chapter text or full-book text. Public research artifacts must remain paraphrased, attributed and chapter-located.