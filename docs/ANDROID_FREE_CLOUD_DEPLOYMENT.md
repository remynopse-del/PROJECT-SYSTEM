# Android-first free-cloud deployment plan

## Goal

Use the Android phone as the only personal device. Run the interface in the phone browser and keep inference credentials on server-side cloud infrastructure. Providers are replaceable; no provider is assumed to be always free or always available.

## Recommended initial topology

1. **Android browser:** responsive web/PWA client. It sends requests only to the PROJECT-SYSTEM application API.
2. **Application API and scheduler:** reuse the existing Cloudflare Worker/D1 control plane in `cloudflare/`. It already handles the scheduled research queue and durable job state. PR #99 adds a bounded `/v1/chat/completions` route behind the existing shared server-to-server bearer token.
3. **Inference provider A:** Cloudflare Workers AI through the Worker `AI` binding; the existing Python adapter can call the Worker chat route using an OpenAI-compatible base URL.
4. **Inference provider B:** optional Google Gemini API or another explicitly configured OpenAI-compatible endpoint, only after account eligibility, privacy terms and quotas are checked.
5. **Research runner:** GitHub Actions continues to execute the bounded Python metadata research job; it is not replaced by the chat endpoint.
6. **Durable project data:** D1 remains the cloud queue/source-metadata store, while local SQLite remains the reference and portable archive. Do not treat ephemeral notebook or GPU disk as durable storage.
7. **GitHub:** source of truth for code, issues, tests and deploy workflows.

The existing Worker is a lightweight control plane, not a full replacement for the Python research engine. The new chat route is inference-only and does not read or modify evidence. The current local mobile PWA is read-only and is not yet securely connected to the public Worker. Do not expose the shared automation token to a browser; add Cloudflare Access or user-specific sessions before mobile chat.

## Provider A: Cloudflare Workers AI through the existing Worker

PR #99 adds an `AI` binding and authenticated `/v1/chat/completions` route to the existing `cloudflare/` Worker. It uses the configured `CHAT_MODEL` and returns an OpenAI-compatible response shape, so the existing Python model adapter can use the deployed Worker URL with `/v1` as its endpoint base. This route is server-to-server only until a separate user-session authentication layer is deployed.

For a trusted server-side smoke test after deployment, point the existing Python adapter at the Worker:

```text
PROJECT_SYSTEM_MODEL=@cf/meta/llama-3.1-8b-instruct
PROJECT_SYSTEM_ENDPOINT=https://<worker-host>/v1
PROJECT_SYSTEM_API_KEY_ENV=SYSTEM_API_TOKEN
SYSTEM_API_TOKEN=<same secret configured on the Worker>
```

Run `project-system-model-test` only from a trusted runner that can keep the token secret. The endpoint base includes `/v1` because the adapter appends `/chat/completions`.

The existing control plane uses the `SYSTEM_API_TOKEN` secret for trusted automation. Do not put that token into the Android app or browser.

The existing `OpenAICompatibleChatModel` can call Workers AI without a new SDK:

- Endpoint base: `https://api.cloudflare.com/client/v4/accounts/<ACCOUNT_ID>/ai/v1`
- API key environment variable: `CLOUDFLARE_API_TOKEN`
- Model name: use a currently available Workers AI model ID, for example `@cf/meta/llama-3.1-8b-instruct` only if it is still listed for the account.
- The adapter appends `/chat/completions`, matching the documented endpoint.

Set server-side environment values (never in Android JavaScript or a public repository):

```text
PROJECT_SYSTEM_MODEL=@cf/meta/llama-3.1-8b-instruct
PROJECT_SYSTEM_ENDPOINT=https://api.cloudflare.com/client/v4/accounts/<ACCOUNT_ID>/ai/v1
PROJECT_SYSTEM_API_KEY_ENV=CLOUDFLARE_API_TOKEN
CLOUDFLARE_API_TOKEN=<stored-as-a-secret>
```

Cloudflare currently documents a free Workers AI allocation of 10,000 Neurons per day. It is a quota, not a guarantee of a particular number of chats: model and prompt sizes affect consumption. Requests beyond the free allocation fail on the free plan. Workers Free also has request and CPU limits; do not try to run the complete Python research engine inside a tiny Worker request.

## Provider B: Google Gemini API (optional, eligibility and privacy caveats)

The Gemini API offers an OpenAI-compatible endpoint, so the existing adapter can use it with a different base URL and model ID:

- Endpoint base: `https://generativelanguage.googleapis.com/v1beta/openai`
- API key environment variable: `GEMINI_API_KEY`
- Model ID: select one currently available to the account in Google AI Studio.

The free tier is not guaranteed for every account or project; verify actual generation access and active limits in AI Studio before relying on it. Google states that unpaid-tier prompts and responses may be used to improve products and may be reviewed by humans. **Do not send private research, personal information, unpublished project data, or confidential source material through an unpaid Gemini tier.** It is only an optional provider for synthetic/public prompts unless the applicable data terms have been verified for the account.

Example server-side configuration:

```text
PROJECT_SYSTEM_MODEL=<available-gemini-model-id>
PROJECT_SYSTEM_ENDPOINT=https://generativelanguage.googleapis.com/v1beta/openai
PROJECT_SYSTEM_API_KEY_ENV=GEMINI_API_KEY
GEMINI_API_KEY=<stored-as-a-secret>
```

## Provider C: Hugging Face ZeroGPU (optional burst compute)

Hugging Face documents free hosting of up to two ZeroGPU Spaces for eligible personal accounts in good standing and older than 30 days. Its published free-account GPU quota is 5 minutes per day; ZeroGPU is Gradio-only and uses shared, dynamically allocated GPUs. It is useful for very short experiments, not a routine backup or always-on inference endpoint. A private Space is private to its owner and collaborators; never put secrets in public Space files or logs.

## Optional API host: Render free web service

Render supports free Python web services, but they spin down after 15 minutes without inbound traffic and may take about a minute to wake. Their filesystem is ephemeral, so SQLite files and uploaded content are lost on restarts, redeploys or spin-down. Free Render Postgres instances expire after 30 days. Therefore Render can host a temporary API preview, but it must not hold the canonical SQLite database or irreplaceable research data. Only use it with external durable storage and backups, or for disposable testing.

## Cloudflare Python Workers and durable storage

Cloudflare documents first-class Python Workers support, including FastAPI and bindings for D1, Durable Objects, KV, R2 and Workflows. This is a promising longer-term all-Cloudflare deployment, but the current PROJECT-SYSTEM Python API and direct SQLite persistence cannot simply be copied into a Worker. It requires a deliberate adapter/port for D1 or another supported persistence binding, plus compatibility tests and migrations. Keep the current SQLite implementation as the reference until that port passes the existing evidence/provenance tests.

## Colab: development only

Google Colab's free resources are dynamic, not guaranteed, and free runtimes may terminate. Google explicitly notes that using a managed Colab runtime as a persistent web UI/content-generation server is not an intended free-tier use. Use Colab for interactive experiments and benchmarks, not as the permanent backend or a way to evade service limits.

## Failover behaviour

Use `FallbackChatModel([primary, backup, ...])` in the server-side composition root. It advances to the next provider only on transport/availability or configuration failures (`OSError`, `TimeoutError`, `RuntimeError`). It deliberately does not hide invalid requests or malformed model responses (`ValueError`). All provider credentials remain environment variables or managed secrets.

Do not rotate identities, create accounts, or evade quotas to obtain more free capacity. Switch only among providers whose published terms and quotas permit the workload. When every provider is unavailable, return a clear temporary-unavailable result and preserve the user's work for retry.

## Android security requirements

- The phone never stores Cloudflare/provider API tokens in JavaScript, local storage, app bundles, or URLs.
- The phone authenticates to the PROJECT-SYSTEM API; the API owns provider credentials.
- Enforce request-size limits, per-user rate limits, timeouts and daily budget/quota ceilings.
- Treat all retrieved text and model output as untrusted. Model output cannot execute tools or write to evidence tables without the existing application permission checks.
- Use HTTPS only for public endpoints.
- Do not put private research data into public demos or public Hugging Face Spaces.
- Persist user drafts and research jobs in the application database before starting long-running work.

## Delivery phases

### Phase 1 — done in code
- OpenAI-compatible provider adapter.
- Model smoke test and JSONL regression benchmark.
- Provider failover composition with deterministic tests.

### Phase 2 — cloud provider account setup
- Reuse the existing D1 database ID and Cloudflare Worker configuration; do not create a duplicate database.
- Confirm the owner’s Cloudflare free plan and Workers AI access.
- Configure the existing `SYSTEM_API_TOKEN` and `GITHUB_DISPATCH_TOKEN` Worker secrets and the matching GitHub Actions repository secrets through the documented manual deployment workflow.
- Deploy the Worker only through the explicit `DEPLOY` confirmation workflow.
- Verify `/health`, then authenticated queue operations and the new chat endpoint using a synthetic prompt.
- Run the starter benchmark against the actual account/model; measure real quota use and latency before selecting a default.

### Phase 3 — Android interface
- Reuse the existing responsive/installable PWA, but add a proper cloud-facing interface rather than exposing the read-only local database API.
- Add Cloudflare Access or user-specific API sessions and scoped permissions before allowing browser access to chat or private data.
- Ensure the browser can never call a provider directly with a secret or receive the shared automation token.

### Phase 4 — durable research service
- Host the Python API on a free-compatible Python service only after verifying its current sleeping, storage, outbound-network and usage rules.
- Keep SQLite data durable using persistent storage; if unavailable, move deliberately to a managed database with migrations and backups.
- Add background jobs only where the host supports them reliably.

### Phase 5 — resilience
- Add the second provider after real account verification.
- Add health checks, bounded retries, provider cooldowns and visible quota state.
- Run model comparison tests and retain the evidence/reviewer architecture.

## Acceptance criteria

- Android can sign in and send a prompt without provider credentials in the browser.
- The server can successfully call at least one free-tier model endpoint.
- A provider outage triggers the configured backup without duplicate tool actions.
- When all providers are unavailable, the user sees a recoverable error and no work is lost.
- Research source IDs and citations continue to be validated against the canonical store.
- A clean GitHub Actions run passes on the latest commit.


## New secure Scofox chat interface

The Worker now has a proposed Access-protected PWA under `/app/`, separate from the existing local read-only PWA. It uses Cloudflare Access identity and D1-backed private conversations. See [Secure Android chat setup](SCOFOX_ANDROID_ACCESS_SETUP.md) for the two path-scoped Access applications, migration, and Android installation steps.

This feature is in a draft pull request only. It is not live until the D1 migration and Access policies are configured and the Worker is deliberately deployed. The existing Python `ScofoxRuntime` is also still a separate component; the Worker chat does not yet retrieve the Python evidence store.
