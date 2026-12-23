import { beforeEach, describe, expect, it } from "vitest";
import { env } from "cloudflare:workers";
import { applyD1Migrations, reset } from "cloudflare:test";
import worker from "../src/index";

const bindings = env as any;
const API_TOKEN = "integration-test-token";
const BASE_URL = "https://scofox.integration.test";

type Identity = { id: string; email: string } | null;

function context(identity: Identity = null) {
  return {
    waitUntil(_promise: Promise<unknown>) {},
    access: {
      getIdentity: async () => identity
    }
  };
}

async function call(
  path: string,
  options: { method?: string; body?: unknown; identity?: Identity; token?: string; origin?: string } = {}
) {
  const method = options.method ?? "GET";
  const headers = new Headers();
  if (options.body !== undefined) headers.set("content-type", "application/json");
  if (options.origin !== "omit") headers.set("origin", options.origin ?? BASE_URL);
  if (options.token) headers.set("authorization", `Bearer ${options.token}`);
  const request = new Request(new URL(path, BASE_URL), {
    method,
    headers,
    body: options.body === undefined ? undefined : JSON.stringify(options.body)
  });
  return worker.fetch(request, bindings, context(options.identity) as never);
}

async function json(response: Response): Promise<any> {
  return response.json();
}

async function createWorld(owner = "owner-a@example.test") {
  const snapshot = {
    schema_version: 1,
    world_seed: 7123,
    tick: -1,
    hour: 8,
    location: "The Ashen Verge",
    habitats: [],
    npcs: [],
    encounter_patterns: [],
    environment_tags: [],
    player_action_tags: [],
    nearby_activity_tags: [],
    faction_tags: [],
    threat_tags: [],
    recent_encounters: {},
    seasonal_growth_per_1000: 0
  };
  const response = await call("/v1/mobile/worlds", {
    method: "POST",
    identity: { id: owner, email: owner },
    body: { snapshot, tick_interval_seconds: 300 }
  });
  expect(response.status).toBe(201);
  const result = await json(response);
  return result.world as { world_id: string; snapshot: Record<string, any> };
}

async function queueAction(worldId: string, owner: string, key: string, tags: string[]) {
  return call(`/v1/mobile/worlds/${worldId}/actions`, {
    method: "POST",
    identity: { id: owner, email: owner },
    body: { idempotency_key: key, tags }
  });
}

async function claimWorld(worldId: string, workerId = "integration-runner") {
  await bindings.DB.prepare(
    "UPDATE system_worlds SET status = 'active', next_tick_at = ? WHERE world_id = ?"
  ).bind("2000-01-01T00:00:00.000Z", worldId).run();
  return call("/v1/world-ticks/claim", {
    method: "POST",
    token: API_TOKEN,
    body: { worker_id: workerId, lease_seconds: 300 }
  });
}

function completionBody(world: { world_id: string; snapshot: Record<string, any> }, workerId: string, actionIds: string[], tags: string[]) {
  const snapshot = world.snapshot;
  const request = {
    tick: 0,
    world_seed: snapshot.world_seed,
    hour: snapshot.hour,
    location: snapshot.location,
    habitats: snapshot.habitats,
    npcs: snapshot.npcs,
    encounter_patterns: snapshot.encounter_patterns,
    environment_tags: snapshot.environment_tags,
    player_action_tags: tags,
    nearby_activity_tags: snapshot.nearby_activity_tags,
    faction_tags: snapshot.faction_tags,
    threat_tags: snapshot.threat_tags,
    seasonal_growth_per_1000: snapshot.seasonal_growth_per_1000,
    action_ids: actionIds
  };
  const report = { tick: 0, habitat_states: [], recent_encounters: {} };
  const state = { ...snapshot, tick: 0, player_action_tags: [] };
  return { worker_id: workerId, tick: 0, request, report, state };
}

beforeEach(async () => {
  await reset();
  await applyD1Migrations(bindings.DB, bindings.TEST_MIGRATIONS);
});

describe("Cloudflare Worker + local D1 integration", () => {
  it("requires an Access identity for mobile routes and rejects cross-origin mutations", async () => {
    const unauthenticated = await call("/v1/mobile/worlds");
    expect(unauthenticated.status).toBe(401);

    const world = await createWorld();
    const crossOrigin = await call(`/v1/mobile/worlds/${world.world_id}/actions`, {
      method: "POST",
      identity: { id: "owner-a@example.test", email: "owner-a@example.test" },
      origin: "https://attacker.example",
      body: { idempotency_key: "cross-origin", tags: ["player:inspect"] }
    });
    expect(crossOrigin.status).toBe(403);
  });

  it("enforces owner isolation for action reads and writes", async () => {
    const world = await createWorld();
    const read = await call(`/v1/mobile/worlds/${world.world_id}/actions`, {
      identity: { id: "owner-b@example.test", email: "owner-b@example.test" }
    });
    expect(read.status).toBe(404);

    const write = await queueAction(world.world_id, "owner-b@example.test", "foreign-write", ["player:inspect"]);
    expect(write.status).toBe(404);

    const list = await call("/v1/mobile/worlds", {
      identity: { id: "owner-b@example.test", email: "owner-b@example.test" }
    });
    expect((await json(list)).worlds).toHaveLength(0);
  });

  it("validates tag-only payloads and rejects unknown fields", async () => {
    const world = await createWorld();
    const invalidTag = await queueAction(world.world_id, "owner-a@example.test", "bad-tag", ["Player prose"]);
    expect(invalidTag.status).toBe(400);

    const unknownField = await call(`/v1/mobile/worlds/${world.world_id}/actions`, {
      method: "POST",
      identity: { id: "owner-a@example.test", email: "owner-a@example.test" },
      body: { idempotency_key: "extra", tags: ["player:inspect"], prose: "not allowed" }
    });
    expect(unknownField.status).toBe(400);
  });

  it("makes retries idempotent and returns claimed actions in FIFO order", async () => {
    const owner = "owner-a@example.test";
    const world = await createWorld(owner);
    const first = await queueAction(world.world_id, owner, "request-1", ["player:inspect"]);
    const second = await queueAction(world.world_id, owner, "request-2", ["player:travel"]);
    expect(first.status).toBe(201);
    expect(second.status).toBe(201);
    const firstAction = (await json(first)).action;
    const secondAction = (await json(second)).action;

    const duplicate = await queueAction(world.world_id, owner, "request-1", ["player:inspect"]);
    expect(duplicate.status).toBe(200);
    const duplicateResult = await json(duplicate);
    expect(duplicateResult.duplicate).toBe(true);
    expect(duplicateResult.action.action_id).toBe(firstAction.action_id);

    const conflict = await queueAction(world.world_id, owner, "request-1", ["player:rest"]);
    expect(conflict.status).toBe(409);

    const claim = await claimWorld(world.world_id);
    expect(claim.status).toBe(200);
    const claimed = (await json(claim)).world;
    expect(claimed.actions.map((action: any) => action.action_id)).toEqual([
      firstAction.action_id,
      secondAction.action_id
    ]);
  });

  it("expires queued actions before returning history", async () => {
    const owner = "owner-a@example.test";
    const world = await createWorld(owner);
    const created = await queueAction(world.world_id, owner, "expires", ["player:wait"]);
    const actionId = (await json(created)).action.action_id;
    await bindings.DB.prepare(
      "UPDATE system_world_actions SET expires_at = ? WHERE action_id = ?"
    ).bind("2000-01-01T00:00:00.000Z", actionId).run();

    const history = await call(`/v1/mobile/worlds/${world.world_id}/actions`, {
      identity: { id: owner, email: owner }
    });
    expect((await json(history)).actions[0].status).toBe("expired");
  });

  it("protects server-only tick claims with the API token and validates leases", async () => {
    const unauthorised = await call("/v1/world-ticks/claim", {
      method: "POST",
      body: { worker_id: "runner" }
    });
    expect(unauthorised.status).toBe(401);

    const invalidLease = await call("/v1/world-ticks/claim", {
      method: "POST",
      token: API_TOKEN,
      body: { worker_id: "runner", lease_seconds: 10 }
    });
    expect(invalidLease.status).toBe(400);
  });

  it("commits a claimed action once and safely replays the same tick", async () => {
    const owner = "owner-a@example.test";
    const world = await createWorld(owner);
    const created = await queueAction(world.world_id, owner, "commit-once", ["player:inspect"]);
    const actionId = (await json(created)).action.action_id;
    const claim = await claimWorld(world.world_id);
    const claimed = (await json(claim)).world;
    const body = completionBody(world, "integration-runner", [actionId], ["player:inspect"]);

    const committed = await call(`/v1/world-ticks/${world.world_id}/complete`, {
      method: "POST", token: API_TOKEN, body
    });
    expect(committed.status).toBe(200);
    expect((await json(committed)).committed).toBe(true);

    const row = await bindings.DB.prepare(
      "SELECT status, consumed_tick FROM system_world_actions WHERE action_id = ?"
    ).bind(actionId).first();
    expect(row).toMatchObject({ status: "consumed", consumed_tick: 0 });

    const replay = await call(`/v1/world-ticks/${world.world_id}/complete`, {
      method: "POST", token: API_TOKEN, body
    });
    expect(replay.status).toBe(200);
    expect((await json(replay)).replayed).toBe(true);
    expect(claimed.actions).toHaveLength(1);
  });

  it("does not partially consume actions when a D1 trigger invalidates one during commit", async () => {
    const owner = "owner-a@example.test";
    const world = await createWorld(owner);
    const created = await queueAction(world.world_id, owner, "race-expiry", ["player:inspect"]);
    const actionId = (await json(created)).action.action_id;
    await claimWorld(world.world_id);

    await bindings.DB.prepare(`
      CREATE TRIGGER expire_selected_action_during_tick
      AFTER INSERT ON system_world_tick_events
      BEGIN
        UPDATE system_world_actions
        SET expires_at = '2000-01-01T00:00:00.000Z'
        WHERE action_id = '${actionId}';
      END
    `).run();

    const body = completionBody(world, "integration-runner", [actionId], ["player:inspect"]);
    const response = await call(`/v1/world-ticks/${world.world_id}/complete`, {
      method: "POST", token: API_TOKEN, body
    });
    expect(response.status).toBe(409);

    const action = await bindings.DB.prepare(
      "SELECT status, consumed_tick FROM system_world_actions WHERE action_id = ?"
    ).bind(actionId).first();
    const savedWorld = await bindings.DB.prepare(
      "SELECT last_tick FROM system_worlds WHERE world_id = ?"
    ).bind(world.world_id).first();
    const events = await bindings.DB.prepare(
      "SELECT COUNT(*) AS count FROM system_world_tick_events WHERE world_id = ?"
    ).bind(world.world_id).first();

    expect(action).toMatchObject({ status: "queued", consumed_tick: null });
    expect(savedWorld).toMatchObject({ last_tick: -1 });
    expect(events).toMatchObject({ count: 0 });
  });

  it("releases failed leases with backoff and pauses a world after five consecutive failures", async () => {
    const world = await createWorld();
    const workerId = "recovery-runner";
    const forgedFailure = await call(`/v1/world-ticks/${world.world_id}/fail`, {
      method: "POST",
      token: API_TOKEN,
      body: { worker_id: "not-the-lease-owner", error: "forged" }
    });
    expect(forgedFailure.status).toBe(409);

    for (let attempt = 1; attempt <= 5; attempt += 1) {
      await bindings.DB.prepare(
        "UPDATE system_worlds SET status = 'active', next_tick_at = ? WHERE world_id = ?"
      ).bind("2000-01-01T00:00:00.000Z", world.world_id).run();
      const claim = await call("/v1/world-ticks/claim", {
        method: "POST",
        token: API_TOKEN,
        body: { worker_id: workerId, lease_seconds: 300 }
      });
      expect(claim.status).toBe(200);
      expect((await json(claim)).world.world_id).toBe(world.world_id);

      const failed = await call(`/v1/world-ticks/${world.world_id}/fail`, {
        method: "POST",
        token: API_TOKEN,
        body: { worker_id: workerId, error: `simulated failure ${attempt}` }
      });
      expect(failed.status).toBe(200);
      const result = await json(failed);
      expect(result.failure_count).toBe(attempt);
      expect(result.status).toBe(attempt === 5 ? "paused" : "active");
    }

    const saved = await bindings.DB.prepare(
      "SELECT status, failure_count, last_error, lease_owner, lease_until, next_tick_at FROM system_worlds WHERE world_id = ?"
    ).bind(world.world_id).first();
    expect(saved).toMatchObject({
      status: "paused",
      failure_count: 5,
      last_error: "simulated failure 5",
      lease_owner: null,
      lease_until: null
    });
    expect(Date.parse(saved.next_tick_at)).toBeGreaterThan(Date.now());
  });

});
