interface Env {
  DB: D1Database;
  SYSTEM_API_TOKEN: string;
}

interface D1Database {
  prepare(query: string): D1PreparedStatement;
  batch<T = unknown>(statements: D1PreparedStatement[]): Promise<D1Result<T>[]>;
}
interface D1PreparedStatement {
  bind(...values: unknown[]): D1PreparedStatement;
  first<T = Record<string, unknown>>(): Promise<T | null>;
  run<T = unknown>(): Promise<D1Result<T>>;
  all<T = Record<string, unknown>>(): Promise<D1Result<T>>;
}
interface D1Result<T = unknown> {
  success: boolean;
  results?: T[];
  meta?: { changes?: number };
}

type JobRow = {
  job_id: string; idempotency_key: string; job_type: string; payload_json: string;
  status: string; attempt_count: number; max_attempts: number; created_at: string;
  updated_at: string; lease_owner: string | null; lease_until: string | null;
  result_json: string | null; last_error: string | null;
};

const ALLOWED_TYPES = new Set(["research.metadata", "research.review", "system.healthcheck"]);
const MAX_BODY_BYTES = 16 * 1024;
const json = (data: unknown, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: {
    "content-type": "application/json; charset=utf-8",
    "cache-control": "no-store",
    "x-content-type-options": "nosniff"
  }});

async function authorised(request: Request, env: Env): Promise<boolean> {
  const header = request.headers.get("authorization") || "";
  const supplied = header.startsWith("Bearer ") ? header.slice(7) : "";
  if (!supplied || !env.SYSTEM_API_TOKEN) return false;
  const encoder = new TextEncoder();
  const a = await crypto.subtle.digest("SHA-256", encoder.encode(supplied));
  const b = await crypto.subtle.digest("SHA-256", encoder.encode(env.SYSTEM_API_TOKEN));
  const aa = new Uint8Array(a), bb = new Uint8Array(b);
  let diff = 0;
  for (let i = 0; i < aa.length; i++) diff |= aa[i] ^ bb[i];
  return diff === 0;
}

async function bodyObject(request: Request): Promise<Record<string, unknown> | null> {
  const length = Number(request.headers.get("content-length") || 0);
  if (length > MAX_BODY_BYTES) return null;
  const text = await request.text();
  if (new TextEncoder().encode(text).byteLength > MAX_BODY_BYTES) return null;
  try {
    const value: unknown = JSON.parse(text);
    return value && typeof value === "object" && !Array.isArray(value)
      ? value as Record<string, unknown> : null;
  } catch { return null; }
}

function publicJob(row: JobRow) {
  return {
    job_id: row.job_id, idempotency_key: row.idempotency_key, job_type: row.job_type,
    payload: JSON.parse(row.payload_json), status: row.status,
    attempt_count: row.attempt_count, max_attempts: row.max_attempts,
    created_at: row.created_at, updated_at: row.updated_at,
    lease_owner: row.lease_owner, lease_until: row.lease_until,
    result: row.result_json ? JSON.parse(row.result_json) : null,
    last_error: row.last_error
  };
}

async function recordUsage(env: Env, field: "api_requests" | "jobs_claimed" | "jobs_completed" | "quota_paused") {
  const now = new Date().toISOString(), day = now.slice(0, 10);
  await env.DB.prepare(`
    INSERT INTO system_usage_daily (usage_day, ${field}, updated_at)
    VALUES (?, 1, ?)
    ON CONFLICT(usage_day) DO UPDATE SET ${field} = ${field} + 1, updated_at = excluded.updated_at
  `).bind(day, now).run();
}

async function handle(request: Request, env: Env): Promise<Response> {
  const url = new URL(request.url);
  if (request.method === "GET" && url.pathname === "/health") {
    try {
      await env.DB.prepare("SELECT 1 AS ok").first();
      return json({ status: "ok", service: "scofox-control-plane", storage: "reachable" });
    } catch {
      return json({ status: "degraded", service: "scofox-control-plane", storage: "unavailable" }, 503);
    }
  }
  if (!await authorised(request, env)) return json({ error: "unauthorised" }, 401);
  await recordUsage(env, "api_requests");
  const now = new Date().toISOString();

  if (request.method === "GET" && url.pathname === "/v1/status") {
    const [control, usage, counts] = await Promise.all([
      env.DB.prepare("SELECT paused, pause_reason, updated_at FROM system_queue_control WHERE singleton_id = 1").first(),
      env.DB.prepare("SELECT * FROM system_usage_daily WHERE usage_day = ?").bind(now.slice(0, 10)).first(),
      env.DB.prepare("SELECT status, COUNT(*) AS count FROM system_jobs GROUP BY status").all()
    ]);
    return json({ service: "scofox-control-plane", queue: control, usage: usage || {}, jobs: counts.results || [] });
  }

  if (request.method === "POST" && url.pathname === "/v1/jobs") {
    const body = await bodyObject(request);
    if (!body) return json({ error: "invalid or oversized JSON body" }, 400);
    const { job_type, payload, idempotency_key } = body;
    const maxAttempts = body.max_attempts === undefined ? 3 : Number(body.max_attempts);
    if (typeof job_type !== "string" || !ALLOWED_TYPES.has(job_type)) return json({ error: "job_type is not allowlisted" }, 400);
    if (typeof idempotency_key !== "string" || !idempotency_key.trim() || idempotency_key.length > 200) return json({ error: "invalid idempotency_key" }, 400);
    if (!payload || typeof payload !== "object" || Array.isArray(payload)) return json({ error: "payload must be an object" }, 400);
    if (!Number.isInteger(maxAttempts) || maxAttempts < 1 || maxAttempts > 10) return json({ error: "max_attempts must be between 1 and 10" }, 400);
    const jobId = crypto.randomUUID();
    const payloadJson = JSON.stringify(payload) ?? "{}";
    if (new TextEncoder().encode(payloadJson).byteLength > 12 * 1024) return json({ error: "payload too large" }, 413);
    await env.DB.prepare(`
      INSERT OR IGNORE INTO system_jobs
      (job_id, idempotency_key, job_type, payload_json, status, attempt_count, max_attempts, created_at, updated_at)
      VALUES (?, ?, ?, ?, 'queued', 0, ?, ?, ?)
    `).bind(jobId, idempotency_key.trim(), job_type, payloadJson, maxAttempts, now, now).run();
    const row = await env.DB.prepare("SELECT * FROM system_jobs WHERE idempotency_key = ?").bind(idempotency_key.trim()).first<JobRow>();
    return row ? json({ job: publicJob(row) }, 201) : json({ error: "could not persist job" }, 500);
  }

  if (request.method === "POST" && url.pathname === "/v1/jobs/claim") {
    const body = await bodyObject(request);
    if (!body || typeof body.worker_id !== "string" || !body.worker_id.trim() || body.worker_id.length > 100) {
      return json({ error: "worker_id is required" }, 400);
    }
    const leaseSeconds = body.lease_seconds === undefined ? 300 : Number(body.lease_seconds);
    if (!Number.isInteger(leaseSeconds) || leaseSeconds < 30 || leaseSeconds > 900) return json({ error: "lease_seconds must be 30..900" }, 400);
    const control = await env.DB.prepare("SELECT paused FROM system_queue_control WHERE singleton_id = 1").first<{paused:number}>();
    if (control?.paused) return json({ job: null, paused: true });
    await env.DB.prepare(`
      UPDATE system_jobs SET status = 'dead_letter', lease_owner = NULL, lease_until = NULL,
      updated_at = ?, last_error = COALESCE(last_error, 'Lease expired after final attempt')
      WHERE status = 'running' AND lease_until <= ? AND attempt_count >= max_attempts
    `).bind(now, now).run();
    const until = new Date(Date.now() + leaseSeconds * 1000).toISOString();
    const row = await env.DB.prepare(`
      UPDATE system_jobs SET status = 'running', attempt_count = attempt_count + 1,
      lease_owner = ?, lease_until = ?, updated_at = ?
      WHERE job_id = (
        SELECT job_id FROM system_jobs
        WHERE attempt_count < max_attempts AND (
          status = 'queued' OR (status = 'running' AND lease_until <= ?)
        ) ORDER BY created_at, job_id LIMIT 1
      ) AND attempt_count < max_attempts
      RETURNING *
    `).bind(body.worker_id.trim(), until, now, now).first<JobRow>();
    if (!row) return json({ job: null, paused: false });
    await recordUsage(env, "jobs_claimed");
    return json({ job: publicJob(row), paused: false });
  }

  const jobMatch = url.pathname.match(/^\/v1\/jobs\/([0-9a-f-]+)\/(complete|fail)$/i);
  if (request.method === "POST" && jobMatch) {
    const body = await bodyObject(request);
    if (!body || typeof body.worker_id !== "string" || !body.worker_id.trim()) return json({ error: "worker_id is required" }, 400);
    const jobId = jobMatch[1], action = jobMatch[2], worker = body.worker_id.trim();
    const row = await env.DB.prepare("SELECT * FROM system_jobs WHERE job_id = ?").bind(jobId).first<JobRow>();
    if (!row) return json({ error: "job not found" }, 404);
    if (row.status !== "running" || row.lease_owner !== worker || !row.lease_until || row.lease_until <= now) {
      return json({ error: "worker does not own an active lease" }, 409);
    }
    if (action === "complete") {
      const result = body.result && typeof body.result === "object" && !Array.isArray(body.result) ? (JSON.stringify(body.result) ?? "{}") : "{}";
      if (new TextEncoder().encode(result).byteLength > 12 * 1024) return json({ error: "result too large" }, 413);
      await env.DB.prepare(`
        UPDATE system_jobs SET status = 'completed', result_json = ?, lease_owner = NULL,
        lease_until = NULL, updated_at = ?
        WHERE job_id = ? AND status = 'running' AND lease_owner = ? AND lease_until > ?
      `).bind(result, now, jobId, worker, now).run();
      await recordUsage(env, "jobs_completed");
    } else {
      const error = typeof body.error === "string" ? body.error.slice(0, 1000) : "unspecified failure";
      const status = row.attempt_count >= row.max_attempts ? "dead_letter" : "queued";
      await env.DB.prepare(`
        UPDATE system_jobs SET status = ?, last_error = ?, lease_owner = NULL,
        lease_until = NULL, updated_at = ?
        WHERE job_id = ? AND status = 'running' AND lease_owner = ? AND lease_until > ?
      `).bind(status, error, now, jobId, worker, now).run();
    }
    const updated = await env.DB.prepare("SELECT * FROM system_jobs WHERE job_id = ?").bind(jobId).first<JobRow>();
    return updated ? json({ job: publicJob(updated) }) : json({ error: "job disappeared" }, 500);
  }

  if (request.method === "POST" && url.pathname === "/v1/queue/pause") {
    const body = await bodyObject(request);
    if (!body || typeof body.paused !== "boolean") return json({ error: "paused boolean is required" }, 400);
    const reason = body.paused && typeof body.reason === "string" ? body.reason.slice(0, 300) : "";
    await env.DB.prepare("UPDATE system_queue_control SET paused = ?, pause_reason = ?, updated_at = ? WHERE singleton_id = 1")
      .bind(body.paused ? 1 : 0, reason, now).run();
    return json({ paused: body.paused, reason });
  }

  return json({ error: "not found" }, 404);
}

export default {
  fetch(request: Request, env: Env): Promise<Response> {
    return handle(request, env);
  }
};
