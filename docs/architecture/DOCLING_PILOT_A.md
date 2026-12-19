# Docling Pilot A: format coverage and locator-preserving extraction

## Status

**Design ready; execution pending.** The current PROJECT-SYSTEM environment does not have the `docling` package installed. No Docling-vs-existing-parser benchmark has been run, no Docling dependency has been added to the runtime, and no adoption decision has been made.

This pilot evaluates Docling as an optional document-ingestion backend. It does not replace the current EPUB spine indexer by assumption.

## Questions the pilot must answer

1. Does Docling improve extraction structure or reading order for the selected input formats?
2. Can every extracted section be mapped back to a stable source locator?
3. Does it preserve chapter/interlude/appendix distinctions and document metadata?
4. What are the runtime, peak-memory, model-download and offline-operation costs?
5. Does it introduce extraction loss, duplication, reordering or unsupported-format failures?

## Evidence boundary

The official Docling supported-format documentation lists EPUB, PDF, Office formats, HTML/XHTML and MIME email among supported inputs:
https://docling-project.github.io/docling/usage/supported_formats/

The EPUB conversion example documents that internal links are converted but anchor target IDs are not preserved in the Docling document representation:
https://docling-project.github.io/docling/_generated/examples/epub_conversion/

Docling's FAQ explains that PDF processing needs locally available model artifacts for offline operation:
https://docling-project.github.io/docling/faq/

These are capability statements from the upstream documentation, not benchmark results for PROJECT-SYSTEM's corpus.

## Pilot sample

Use only synthetic fixtures, public-domain/open-licensed examples, or user-provided documents whose processing permission is recorded for this purpose. Keep each sample's provenance and permission basis in the private test manifest.

Minimum sample set:

- EPUB: one synthetic or permission-cleared book with numbered chapters, unnumbered interludes, front matter, footnotes and internal links.
- PDF: one text PDF and one scanned or mixed-layout PDF, if OCR is in scope.
- Office: one DOCX with headings and tables; optionally XLSX/PPTX if those formats are needed.
- Email: one EML with headers, body and attachment metadata.

Do not use copyrighted HWFWM book text as a public fixture. Do not commit raw source documents or extracted full text.

## Comparison protocol

For each input, run the current format-specific parser (where one exists) and Docling against the exact same bytes. Record the source SHA-256 and parser versions.

For EPUB, the existing `tools/epub_chapter_index.py` remains the reference for package metadata, OPF spine order, chapter hrefs and numbered chapter labels. Compare Docling's structural output against this map, but do not replace href-based locators with inferred heading positions.

For formats without an existing PROJECT-SYSTEM parser, compare against a manually reviewed fixture manifest containing expected headings, section order, table dimensions, page numbers or message headers as applicable.

Measure:

- Conversion success/failure and explicit failure reason.
- Heading count, hierarchy and exact heading text.
- Reading-order agreement with the fixture.
- Chapter/section boundary precision and recall.
- Table count and row/column dimensions.
- Metadata/header field accuracy.
- Missing, duplicated and reordered text using locally computed counts/hashes; do not store source text in benchmark output.
- Locator coverage: proportion of extracted units resolving to a stable source location.
- Wall-clock runtime and peak resident memory.
- Model-artifact size and cold-start cost for PDF/OCR.
- Repeat-run stability of the metadata result.

Run each case at least three times for timing; report median and range. Separate cold-start from warm-run timings. Record hardware, OS, Python version, Docling version, configuration and model versions.

## Hard acceptance gates

A candidate backend is **not adoptable** unless all applicable gates pass:

1. **Provenance:** every output record retains source ID, SHA-256, parser/version and a stable source locator.
2. **Locator fidelity:** EPUB outputs retain the original OPF spine position and XHTML href through an explicit mapping. If Docling cannot preserve or reconstruct that mapping without guessing, keep the current EPUB indexer authoritative.
3. **Coverage:** no silent loss of front matter, interludes, epilogues, appendices, footnotes, tables or relevant metadata in the fixture set.
4. **Correctness:** measured heading, order and table results meet or exceed the existing parser or the manually reviewed expected fixture.
5. **Privacy/copyright:** benchmark artifacts contain only aggregate metrics, hashes, parser metadata and permitted paraphrases—not raw book text.
6. **Reproducibility:** pinned versions/configuration and deterministic fixture outputs; any nondeterminism is documented.
7. **Operations:** resource use and model requirements are acceptable for the intended offline/mobile-adjacent workflow.

A higher extraction score cannot compensate for lost source locators.

## Output schema

The benchmark report should contain one record per input and parser:

- `sample_id`, `source_sha256`, `permission_basis`, `format`
- `parser_name`, `parser_version`, `configuration_hash`
- `status`, `failure_class`
- `document_count`, `heading_count`, `table_count`
- `expected_unit_count`, `matched_unit_count`, `missing_unit_count`, `duplicate_unit_count`
- `locator_total`, `locator_resolved`, `locator_unresolved`
- `runtime_ms`, `peak_memory_bytes`, `cold_start`
- `text_persisted`: always `false` for committed benchmark artifacts

Never store extracted document text in the report.

## Execution plan

1. Create or select the permission-cleared fixture set and its manually reviewed expected manifest.
2. Pin a Docling version in an isolated optional environment; do not add it to the core runtime dependencies.
3. Run the existing EPUB indexer and Docling on the EPUB fixture; inspect whether each Docling section can be mapped to the exact original href and spine position.
4. Run Docling on PDF, DOCX and EML fixtures, checking page/section/header/table locators.
5. Repeat runs, collect resource metrics and generate a metadata-only report.
6. Review failures and source-locator mismatches manually.
7. Make a format-by-format adoption decision. It is valid to adopt Docling for PDF/DOCX/EML while retaining the custom EPUB indexer.

## Current decision

**No adoption yet.** Docling is not installed in the current execution environment, and the benchmark fixtures/results are not yet available. The current EPUB parser remains authoritative. The next implementation step is to provision a small permission-cleared fixture set and an isolated, pinned Docling environment, then run the protocol above.
