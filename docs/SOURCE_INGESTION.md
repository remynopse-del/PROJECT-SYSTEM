# Source registry and ingestion boundary

The first ingestion milestone is deliberately metadata-first. It registers sources and links them to claims without copying or downloading source text.

## Register a source

```bash
project-system add-source --title "Paper title" --url "https://example.org/paper" --publisher "Publisher"
project-system list-sources
```

The source record stores a stable identifier, title, URL, publisher, publication date when known, access timestamp, and access/licensing notes.

## Provenance links

A claim may be linked to a source with one of three relationships:

- `supports`
- `contradicts`
- `context`

The relationship describes how the source relates to the claim; it does not itself certify the source or prove the claim.

## Next ingestion stages

1. Add adapters for explicitly permitted public metadata APIs and open repositories.
2. Store retrieval timestamps, canonical URLs, content hashes, licence/access metadata, and parser versions.
3. Extract candidate atomic claims with source offsets or stable passage identifiers.
4. Require review before promoting extracted claims into the knowledge base.
5. Add duplicate detection, source independence analysis, and contradiction suggestions.

## Access and copyright

Do not bypass access controls, paywalls, or robots restrictions. Do not bulk-copy copyrighted books or articles. Prefer open-access full text, public-domain material, licensed data, user-authorised uploads, and permitted metadata/abstract endpoints. The registry is designed to preserve provenance even when only metadata or an abstract may lawfully be retained.
