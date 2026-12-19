# LitRPG book intake and email discovery

## Purpose

Use this workflow to build a complete, auditable inventory of LitRPG material without assuming that an email attachment or purchased copy grants permission for bulk text extraction.

## Intake stages

1. **Discover** email threads and attachment metadata (title, filename, format, sender, date, size).
2. **Deduplicate** candidate files using SHA-256 where the file can be accessed. Keep book editions distinct.
3. **Identify** title, author, edition, volume, chapter range, and likely series order. Mark uncertain metadata for review.
4. **Permission review**: record one of `user_authored`, `public_domain`, `open_license`, or `explicit_permission`. Record licence/permission details where applicable. Otherwise leave the chapter in `awaiting_permission`.
5. **Ingest** only chapters with a recorded permission basis. Extract concise paraphrased mechanics, never retain raw chapter text in the canon catalogue.
6. **Human review**: check every extracted mechanic against its cited chapter, separating explicit canon from inference, disputed interpretation, fan theory, and original game design.
7. **Coverage**: track discovered, awaiting permission, authorised, processing, processed, reviewed, and rejected chapters. Never call a book complete until all expected chapters are accounted for and reviewed.

## Email discovery

Email is a discovery and inventory source, not a blanket licence. Keep private email message identifiers and attachment bytes out of public Git history. Store only the minimum metadata required for a local intake record. Do not upload books or chapter text to this public repository.

## Supported permission bases

- `user_authored`: the user created the text and can authorise processing.
- `public_domain`: the work is verified to be in the public domain in the relevant jurisdiction.
- `open_license`: record the exact licence and applicable version/URL.
- `explicit_permission`: record who granted permission, scope, and date.

A purchased or borrowed copy alone is not treated as permission for bulk ingestion or redistribution. Do not bypass DRM, paywalls, or access controls.

## Implementation

The `project_system.canon_intake` module stores book/chapter metadata and coverage states in SQLite. New chapters default to `awaiting_permission`. A permission basis is required before processing. The module stores an optional SHA-256 checksum, not source bytes.
