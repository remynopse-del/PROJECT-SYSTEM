# Magic Claims Ledger

**Status:** Initial schema and seed questions; no extraordinary claim is validated here.
**Purpose:** Make claims precise enough to research, compare, test, challenge and update without conflating cultural documentation with proof of supernatural causation.

## Required claim fields

- claim_id: stable identifier.
- claim_text: neutral statement attributed to its source/community.
- tradition_context: community, region, period, practitioner context and local terminology.
- claim_type: historical, textual, ethnographic, psychological/social, physiological, material, predictive, extraordinary empirical, metaphysical/theological or fictional.
- operational_definition: observable outcome, population/material, conditions, measurement and time window; use not_testable_as_stated where appropriate.
- source_ids and exact page/section/chapter locator.
- supporting_evidence and contrary_evidence, including nulls and failed replications.
- ordinary_explanations: psychological, physiological, social, environmental, chemical, physical, statistical or information pathways.
- study_quality: design, preregistration, blinding, controls, sample size, measurement validity, analysis and conflicts.
- independence_group: sources derived from the same evidence chain must not count as independent.
- confidence: unassessed, low, moderate or high for this specific proposition, with rationale.
- uncertainty, falsification_or_revision, replication_status.
- safety_ethics: consent, privacy, cultural permissions, hazards and review.
- status: lead, documented_practice, under_review, testable_protocol_needed, tested, replicated, rejected_or_revised or not_empirically_testable.

## Seed ledger

| ID | Neutral claim/question | Type | Status | Evidence needed |
|---|---|---|---|---|
| CLM-001 | A named community historically used a particular protective charm or ritual. | Historical/ethnographic | Lead; not source-verified | Primary records, oral histories with consent, practitioner accounts, dates and local terms. Establishes practice, not supernatural protection. |
| CLM-002 | A specified ritual changes participants' reported stress, confidence or social support. | Psychological/social | Protocol needed | Ethical consent-based study, validated measures, baseline/comparison and expectancy controls. |
| CLM-003 | A named divination method predicts a pre-defined outcome better than chance or baseline. | Predictive empirical | Protocol needed | Preregistered forecasts, sealed timestamps, blinded scoring, fixed rules, base-rate comparison and replication. |
| CLM-004 | A healing practice improves a defined health outcome beyond placebo, standard care and natural recovery. | Clinical/physiological | Not validated; safety-critical | Ethics approval, qualified clinical oversight, prospective protocol and controls. Never delay or replace evidence-based care. |
| CLM-005 | A ritual causes a measurable material change without a known physical pathway. | Extraordinary material | Unassessed | Calibrated instruments, chain of custody, blinded independent measurement, environmental controls and replication. |
| CLM-006 | A practitioner obtains information unavailable through ordinary sensory or information channels. | Extraordinary information | Unassessed | Preregistered target selection, isolation from leakage, randomisation, independent scoring, complete data and replication. |
| CLM-007 | A historical alchemical procedure produced a useful material or chemical result. | Historical/material | Case-specific research | Original recipe provenance, historical apparatus/context and modern analysis where safe; no hazardous reconstruction. |
| CLM-008 | A particular magical entity or metaphysical agent exists independently of human belief. | Metaphysical/extraordinary | Not testable as stated | Define a narrower observable prediction if one is claimed; keep theological/philosophical interpretation distinct. |
| CLM-009 | A fictional spell, mana pool, class or System can be implemented as a consistent game mechanic. | Fictional mechanic | Design task | Formal rules, deterministic tests, balancing and simulation evaluation; no inference about real-world magic. |


## Global supernatural case categories

Use these as case families for future records; each specific event or claim needs its own stable ID and operational definition.

- Apparition/haunting/poltergeist report: document witness experience, timing, environmental conditions, contemporaneous records and alternatives separately from a ghost interpretation.
- Mediumship/spirit communication: distinguish subjective experience, historical practice, information claims and controlled blinded tests.
- Telepathy/clairvoyance/remote viewing/precognition: preregister target selection, prevent information leakage, use blinded scoring and compare with base rates.
- Psychokinesis/mind-matter: calibrated instruments, controls against vibration/static/heat/airflow/fraud, preregistered analysis and replication.
- Near-death/out-of-body: record clinical context, timing, medication, memory formation and independently verifiable perception claims without assuming a metaphysical conclusion.
- UAP/UFO: preserve original sensor files, metadata, calibration, time synchronization, viewing geometry and aviation/weather/astronomy context.
- Cryptid/unknown animal: provenance of biological samples, chain of custody, genetic reference databases, expert taxonomy and ecological plausibility.
- Reincarnation/past-life memory: interview timing, prior exposure, family/social information channels, independent records and cultural context.
- Anomalous healing/miracle: defined clinical outcomes, appropriate ethics/clinical oversight, baseline rates and standard care; never delay treatment.
- Mystical/religious/entity encounters: document the experience and cultural/theological interpretation without collapsing distinct traditions into one ontology.
- Unexplained physical/environmental event: raw measurements, calibration, independent instruments, environmental controls and replication.

## Promotion rules

1. A historical source is not proof of the effect it describes.
2. Testimony, popularity, repeated internet reporting or one positive study do not establish a claim.
3. Preserve null results, adverse outcomes, failed replications and disagreements.
4. Count independent evidence chains, not websites repeating one source.
5. Scope conclusions to tested conditions.
6. No dangerous substances, self-harm, deprivation, coercion, unsupervised medical intervention or hazardous experiments.
7. Respect cultural protocols; do not expose practitioners to stigma or harm.
8. Fictional rules remain labelled fiction.

## Workflow

source discovered -> provenance verified -> terminology/context checked -> claim extracted with locator -> evidence class assigned -> ordinary explanations and contrary evidence searched -> operational definition assessed -> protocol/ethics review if testable -> results and nulls recorded -> independent replication -> scoped confidence update.

The ledger should ultimately be machine-readable with schema validation and stable IDs. This Markdown file is the readable review layer, not yet the production database.
