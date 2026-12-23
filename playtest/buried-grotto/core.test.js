import test from "node:test";
import assert from "node:assert/strict";
import {
  MAP_WIDTH, MAP_HEIGHT, createGameState, evaluateDetection, movePlayer,
  beginDetectedCombat, playerAttackFromExploration, playerCombatAction,
  collectNearbyResource, serializeGame, restoreGame, tickWorld,
} from "./core.js";

test("the vertical slice starts with an expanded 40 by 28 map", () => {
  const state = createGameState();
  assert.equal(MAP_WIDTH, 40);
  assert.equal(MAP_HEIGHT, 28);
  assert.equal(state.map.length, MAP_HEIGHT);
  assert.equal(state.map[0].length, MAP_WIDTH);
  assert.equal(state.monster.hp, 18);
  assert.equal(state.player.hp, 24);
});

test("proximity alone never starts combat", () => {
  const state = createGameState();
  state.player.x = 27;
  state.player.y = 14;
  state.player.lantern = 0;
  state.player.noise = 0;
  assert.equal(evaluateDetection(state).detected, false);
  assert.equal(beginDetectedCombat(state), false);
  assert.equal(state.mode, "explore");
});

test("walls block visual detection", () => {
  const state = createGameState();
  state.player.x = 8;
  state.player.y = 2;
  state.monster.x = 12;
  state.monster.y = 2;
  assert.equal(evaluateDetection(state).detected, false);
});

test("a visible hostile detection switches to tactical combat without a free attack", () => {
  const state = createGameState();
  state.player.x = 27;
  state.player.y = 14;
  assert.equal(beginDetectedCombat(state), true);
  assert.equal(state.mode, "combat");
  assert.deepEqual(state.combat.committedActionIds, []);
  assert.equal(state.player.hp, state.player.maxHp);
  assert.equal(state.monster.hp, state.monster.maxHp);
});

test("the attack that starts combat is recorded and resolved exactly once", () => {
  const state = createGameState();
  state.player.x = 27;
  state.player.y = 14;
  const result = playerAttackFromExploration(state);
  assert.equal(result.combatStarted, true);
  assert.equal(state.mode, "combat");
  assert.equal(state.monster.hp, 13);
  assert.equal(state.combat.committedActionIds.length, 1);
  assert.equal(state.combat.committedActionIds[0], "action-1");
  assert.equal(state.player.hp, 24);
  assert.equal(state.player.status.disoriented, 1);
});

test("the fixed monster threat does not scale with player progression", () => {
  const first = createGameState(5);
  const second = createGameState(5);
  second.player.rank = "Diamond";
  second.player.essences = 4;
  second.player.hp = 1000;
  assert.equal(first.monster.hp, second.monster.hp);
  assert.equal(first.monster.speed, second.monster.speed);
  assert.equal(first.monster.sightRange, second.monster.sightRange);
});

test("nearby resources are collected into inventory", () => {
  const state = createGameState();
  state.player.x = 3;
  state.player.y = 3;
  const result = collectNearbyResource(state);
  assert.equal(result.ok, true);
  assert.equal(state.player.inventory.glowstone, 2);
  assert.equal(state.resources[0].collected, true);
});

test("combat ability spends mana and applies its authored cooldown", () => {
  const state = createGameState();
  state.player.x = 27;
  state.player.y = 14;
  beginDetectedCombat(state);
  assert.equal(state.combat.order[state.combat.turnIndex], "player");
  const result = playerCombatAction(state, "cinder");
  assert.equal(result.ok, true);
  assert.equal(state.player.mana, 5);
  assert.equal(state.monster.hp, 11);
});

test("save data round-trips and rejects incompatible versions", () => {
  const state = createGameState(123);
  movePlayer(state, 1, 0);
  const restored = restoreGame(serializeGame(state));
  assert.deepEqual(restored, state);
  assert.throws(() => restoreGame(JSON.stringify({ version: 99, state })), /different prototype version/);
});

test("seeded cave generation is repeatable but varies between seeds", () => {
  const first = createGameState(77);
  const repeated = createGameState(77);
  const alternate = createGameState(78);
  assert.deepEqual(first.map, repeated.map);
  assert.deepEqual(first.floor, repeated.floor);
  assert.notDeepEqual(first.floor, alternate.floor);
  for (const [x, y] of [[2, 2], [38, 26], [28, 14], [4, 3], [6, 10], [17, 4], [17, 11], [34, 5], [34, 24], [24, 24], [10, 22]]) {
    assert.equal(first.map[y][x], ".");
  }
});

test("an unseen hostile hit starts combat and preserves that hit exactly once", async () => {
  const { hostileHitFromExploration } = await import("./core.js");
  const state = createGameState();
  state.player.x = 27;
  state.player.y = 14;
  state.player.lantern = 0;
  state.player.noise = 0;
  const result = hostileHitFromExploration(state, 5);
  assert.equal(result.combatStarted, true);
  assert.equal(state.combat.trigger, "hostile_hit_player");
  assert.equal(state.player.hp, 19);
  assert.deepEqual(state.combat.committedActionIds, ["action-1"]);
  assert.equal(state.combat.order[state.combat.turnIndex], "player");
});

test("tactical movement consumes the player's turn and remains grid-legal", () => {
  const state = createGameState();
  state.player.x = 27;
  state.player.y = 14;
  beginDetectedCombat(state);
  assert.equal(state.combat.order[state.combat.turnIndex], "player");
  const result = playerCombatAction(state, "move-up");
  assert.equal(result.ok, true);
  assert.deepEqual([state.player.x, state.player.y], [27, 13]);
  assert.equal(state.combat.order[state.combat.turnIndex], "player");
  assert.equal(state.combat.round, 2);
});

test("the world advances and the monster patrols without player movement", () => {
  const state = createGameState();
  const start = [state.monster.x, state.monster.y];
  tickWorld(state);
  assert.equal(state.tick, 1);
  assert.deepEqual([state.monster.x, state.monster.y], start);
  tickWorld(state);
  assert.equal(state.tick, 2);
  assert.notDeepEqual([state.monster.x, state.monster.y], start);
  assert.equal(state.mode, "explore");
});


test("all resource chambers, the mandrake chamber and the exit remain connected", () => {
  const state = createGameState(991);
  const queue = [[2, 2]], seen = new Set(["2,2"]);
  for (let i = 0; i < queue.length; i++) {
    const [x, y] = queue[i];
    for (const [dx, dy] of [[1,0],[-1,0],[0,1],[0,-1]]) {
      const nx=x+dx, ny=y+dy, key=nx+","+ny;
      if (state.map[ny]?.[nx] === "." && !seen.has(key)) { seen.add(key); queue.push([nx,ny]); }
    }
  }
  for (const [x,y] of [[38,26],[28,14],[34,5],[34,24],[24,24],[10,22]]) assert.ok(seen.has(x+","+y));
});

test("Scofox offers cautious tactical and slow-progression guidance", async () => {
  const { scofoxReply } = await import("./core.js");
  const state = createGameState();
  scofoxReply(state, "What strategy do you recommend for combat?");
  assert.match(state.scofox.messages.at(-1).text, /detection|mana|Guard/i);
  scofoxReply(state, "How should I progress my abilities and rank?");
  assert.match(state.scofox.messages.at(-1).text, /hidden scaling|meaningful encounters/i);
});
