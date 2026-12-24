# Read-only D1 migration audit

This repository includes a manually triggered GitHub Actions workflow at `.github/workflows/cloudflare-d1-readonly-audit.yml`.

It runs exactly one Wrangler operation:

```sh
npx --yes wrangler@4 d1 migrations list scofox-system-db --remote
```

This lists the remote migration history for the existing `scofox-system-db` database. It does not apply migrations, change Worker code, alter bindings, create resources, or configure Cloudflare Access.

## One-time owner setup

In the GitHub repository settings for `remynopse-del/PROJECT-SYSTEM`, add these Actions secrets:

- `CLOUDFLARE_READONLY_API_TOKEN`: a Cloudflare API token scoped to the account that owns Scofox, with **D1:Read** permission only.
- `CLOUDFLARE_ACCOUNT_ID`: the account ID for that same Cloudflare account.

Do not use a Global API Key, an edit token, a Workers deployment token, or the Scofox application token. Do not paste the token into chat, workflow files, repository variables, or logs. If Wrangler reports that it needs a permission beyond D1 read, stop and review the exact permission request rather than broadening the token automatically.

## Run the audit

1. First merge the reviewed pull request that adds this workflow. GitHub only enables manual `workflow_dispatch` for workflows present on the default branch.
2. Add the two Actions secrets listed above.
3. Open the repository's **Actions** tab and select **Read-only Cloudflare D1 migration audit**.
4. Choose **Run workflow** on `main`.
5. Open the run and read the **Inspect migration history** step output.

The result should show which migrations are recorded in the remote database. Compare it with the expected sequence:

- `0001_initial.sql` — already applied according to the last verified operational record.
- `0002_mobile_conversations.sql` — required for mobile chat sessions and messages.
- `0003_reviewed_knowledge.sql` — required for reviewed-knowledge evidence snapshots.

Do not infer that a migration is applied merely because its SQL file exists in Git. Use the remote list output as the source of truth. If the audit shows 0002 and 0003 pending, stop there: applying them is a separate production database change and requires explicit approval.

## Security properties

- Manual `workflow_dispatch` only; no pull-request or push trigger.
- No checkout or execution of repository scripts.
- GitHub job permission is read-only `contents: read`.
- Credentials are read from encrypted Actions secrets and are not printed.
- The only Wrangler command is `d1 migrations list`; no `migrations apply`, `deploy`, `secret put`, or Access mutation command is present.

This workflow is an inspection aid, not a deployment pipeline. It does not replace checking the target account and database identity before any future write operation.
