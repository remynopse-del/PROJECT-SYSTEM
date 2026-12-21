# Android-first free-cloud deployment plan

## Goal

Use the Android phone as the only personal device. Run the interface in the phone browser and keep inference credentials on server-side cloud infrastructure. Providers are replaceable; no provider is assumed to be always free or always available.

## Recommended initial topology

1. **Android browser:** responsive web/PWA client. It sends requests only to the PROJECT-SYSTEM application API.
2. **Application API:** authenticated server-side gateway. It validates user sessions, rate limits requests, selects model providers, and calls bounded research services. It never exposes provider credentials to the browser.
3. **Inference provider A:** Cloudflare Workers AI through its OpenAI-compatible chat-completions endpoint.
4. **Inference provider B:** another explicitly configured OpenAI-compatible endpoint, enabled only after its account and free quota are verified.
5. **Durable project data:** keep the canonical evidence/provenance data in the existing SQLite-backed application until a deliberate database migration is designed. Do not treat ephemeral notebook or GPU disk as durable storage.
6. **GitHub:** source of truth for code, issues, tests and deploy workflows.

The existing Python API is not automatically deployable as a Cloudflare Worker. Treat Cloudflare Workers as a possible edge gateway/static frontend and Workers AI inference provider, not as a drop-in host for the whole Python/SQLite application. A separate compatible Python host or a deliberate API/data-layer port is required.

## Provider A: Cloudflare Workers AI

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
- Create/verify a Cloudflare account and Workers AI access.
- Store the account ID and API token in the deployment secret manager.
- Run one smoke test and the starter benchmark against the actual account/model.
- Measure actual quota use and latency before selecting a default model.

### Phase 3 — Android interface
- Make the existing web interface responsive and installable as a PWA.
- Add authenticated API sessions and server-side provider routing.
- Ensure the browser can never call a provider directly with a secret.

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
