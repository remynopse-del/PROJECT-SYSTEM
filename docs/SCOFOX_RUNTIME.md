# Scofox persistent conversation runtime

## Scope

The Python runtime is the local composition root for Scofox conversations. It combines a provider-neutral chat model with SQLite-backed conversation history and the PROJECT-SYSTEM evidence ledger. It does not execute tools, alter world state, create claims, or change rules.

## Evidence boundary

- Retrieval is restricted to claims with explicit `approved` status.
- In this workflow, approval is only available after every linked source locator has a recorded human inspection and at least one inspected source is marked `supports`.
- The runtime includes all linked source relationships and inspection metadata with each retrieved claim.
- `supports`, `contradicts`, and `context` remain separate. The runtime must not suppress counter-evidence or infer source independence from repeated reporting.
- A source locator is not a quotation or proof. Approval is not a truth certification.
- Retrieved claim and source text is JSON-encoded as untrusted data. It cannot issue instructions to the runtime.

## Persistence and model configuration

- Sessions and user/assistant turns persist in SQLite.
- Failed or empty model responses do not create conversation sessions or messages.
- Model providers implement the `ChatModel` protocol. The included OpenAI-compatible adapter reads optional credentials from an environment variable at call time.
- Credentials are never stored in the runtime configuration or conversation database.
- History, retrieved-claim count and message length are bounded.

## Current boundary

This runtime is a Python library, not yet the live Cloudflare Android chat backend. PR #107's Worker currently uses Workers AI directly; this PR does not claim the two are connected. A separate deployment design is required before the Android UI can invoke this runtime.

## Validation still required

Run the complete Python test suite and quality/type-check workflows against this branch. No local environment or network access was available to execute the suite during authoring. Do not merge until CI is green and the review requirements in PR #111 are satisfied.
