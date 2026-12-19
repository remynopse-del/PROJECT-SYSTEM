# LitRPG canon ingestion

This workflow extracts structured fictional System mechanics from authorised chapter text. It does not train model weights and does not download books.

## Permission gate

Accepted permission bases:
- User-authored material.
- Public-domain material.
- Openly licensed material, with licence details recorded.
- Material covered by explicit permission, with permission details recorded.

Owning or purchasing a copy does not automatically establish permission to bulk process, redistribute, or store the full text. Do not bypass DRM, paywalls, or access controls. Do not scrape copyrighted books. Use authorised uploads or licensed/public-domain texts.

## Extraction process

1. Register the bibliographic source and its permission basis.
2. Supply one chapter or a bounded excerpt through `AuthorizedChapter`.
3. The extractor treats the chapter as untrusted data and asks the model for structured, paraphrased mechanics.
4. Each record is linked to the book, edition, chapter, and source ID.
5. Mechanics are labelled explicit or inferred; inference is never silently promoted to canon.
6. The SQLite canon catalogue stores extracted mechanics and chapter coverage, not raw chapter text.
7. Review extracted records against the original authorised chapter before treating them as accepted canon.

## Mechanic categories

Attributes, classes, skills, ranks, levels, progression, quests, rewards, items, world rules, System origins, costs, restrictions, exceptions, and other mechanics.

## Canon boundaries

- Keep each book, edition, and chapter distinct.
- Separate explicit text from interpretation and inference.
- Keep fan theories and community speculation outside canon records unless explicitly labelled.
- Record missing chapters and volumes; do not claim complete coverage when only selected chapters were processed.
- Original game adaptations must be labelled as adaptations, not source canon.

The extractor is a first-pass assistant. It does not verify copyright ownership, prove a model's extraction correct, or replace human review.
