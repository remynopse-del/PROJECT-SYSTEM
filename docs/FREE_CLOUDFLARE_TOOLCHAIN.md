# Free-first Cloudflare toolchain

This document records how the repository owner's three Cloudflare-related forks fit the existing Scofox infrastructure. It is intentionally a planning and operations guide: it does not create resources, change bindings, apply migrations, configure Access, or deploy a Worker.

## Existing infrastructure (do not recreate)

The existing control plane is configured in `cloudflare/wrangler.toml`:

- Worker: `scofox-control-plane`
- Existing D1 database: `scofox-system-db`
- Worker entry point: `src/index.ts`
- Migration directory: `migrations/`
- Workers AI binding: `AI`
- Static app assets: `public/`

Keep using this Worker and database. Do not create a second D1 database to support the same service.

The repository's deployment boundary is important: Cloudflare Workers Builds is connected to the `cloudflare/` directory on `main`. A merge that changes files under that directory may publish code automatically. GitHub Actions type-checking is not the deployment mechanism.

## The three owner forks

| Fork | Appropriate role | Current recommendation |
|---|---|---|
| `remynopse-del/wrangler-action` | GitHub Actions integration for Wrangler commands | Keep as a source/reference fork. Use a pinned, reviewed action version for preview-only workflows; do not add a production deploy trigger. |
| `remynopse-del/opentofu` | Infrastructure-as-code engine | Keep available for a later infrastructure-as-code phase. Do not introduce state management until existing Cloudflare resources have been inventoried and an import/state-backup plan is reviewed. |
| `remynopse-del/terraform-provider-cloudflare` | Cloudflare resource provider | Use only after testing the exact provider version with OpenTofu. Do not assume compatibility merely because both projects use Terraform-style configuration. |

These forks are source repositories, not deployed services. They do not themselves create Cloudflare resources or provide free storage.

## Safe use of Wrangler

Wrangler is the right first tool for the existing Worker and D1 database. Prefer these read-only inspection commands from the `cloudflare/` directory:

```sh
npx wrangler whoami
npx wrangler d1 migrations list scofox-system-db --remote
```

Before any migration, verify the account and database identity and inspect the complete pending migration list. The intended mobile migration sequence is `0002_mobile_conversations.sql`, then `0003_reviewed_knowledge.sql`. Do not apply either migration as part of ordinary CI. Do not apply unrelated world-tick migrations from unmerged feature work.

A Wrangler dry run can be used to inspect a proposed Worker bundle, but a dry run is not proof that a deployment or Android sign-in works. Keep preview deployment isolated from the production Worker.

## Storage plan: use R2 only when a concrete need exists

Cloudflare R2 is the natural object-storage option for future user-owned files, exports, generated assets, and larger research artefacts. It is separate from D1:

- D1 remains the relational store for users, sessions, metadata, indexes, and references.
- R2 stores binary objects; D1 stores their keys, ownership, content type, size, checksum, and lifecycle metadata.
- Browser clients must upload through a narrowly scoped, authenticated Worker route or short-lived upload authorization. Never expose account credentials or broad API tokens.
- Every object key must be owner-scoped; reads, writes, deletion, size limits, content-type validation, and quotas must be enforced server-side.
- Do not store secrets or private credentials in R2.

No R2 bucket or binding is declared in the current Wrangler configuration. Do not add a live binding or create a bucket until the intended use, retention, access model, and account-level free-tier limits have been checked. A bucket binding in configuration is not a substitute for creating the bucket, and creating a bucket is a real account mutation.

## Infrastructure-as-code adoption gate

Do not let OpenTofu or the Cloudflare provider manage the existing Worker, D1 database, Access applications, or secrets until all of the following are complete:

1. Inventory the actual Cloudflare resources and their current settings.
2. Select and pin a tested OpenTofu and provider version combination.
3. Confirm the provider works with OpenTofu using a disposable test resource or isolated test account.
4. Back up and protect the state file; never commit state or credentials.
5. Import existing resources rather than recreating them.
6. Review a plan and its destructive-change list before any apply.
7. Obtain explicit approval before applying changes to production.

Until then, use Wrangler for narrow, directly inspectable operations and keep account changes manual and separately approved.

## Security and release guardrails

- No Cloudflare API token, D1 credential, `SYSTEM_API_TOKEN`, or `SCOFOX_API_TOKEN` belongs in source code, browser storage, URLs, prompts, or character cards.
- The public Gemma Stories Worker must not proxy the private Scofox API.
- Keep Scofox `/app*` and `/v1/mobile*` behind Cloudflare Access, restricted to the owner's intended identity.
- Do not enable Access before the required mobile D1 migrations are applied and verified.
- Do not apply migrations, change Access policies or secrets, create R2 buckets, merge production-bound changes, or deploy production without explicit release approval.
- Prefer GitHub-hosted standard runners and legitimate free quotas. Never evade provider limits or silently incur charges.

## Next safe sequence

1. Continue reviewing the existing Gemma Stories preview PR and Scofox feature PR independently; neither implies production release approval.
2. Verify the current remote D1 migration state before planning any owner-side setup.
3. Finish the Access and Android sign-in checklist only after the migrations are confirmed.
4. Add R2 only when a specific feature needs object storage and the free-tier limits and retention policy are confirmed.
5. Consider OpenTofu adoption only after the import/state safety gate above is satisfied.
