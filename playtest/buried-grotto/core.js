export const MAP_WIDTH = 40;
export const MAP_HEIGHT = 28;
export const TILE_SIZE = 32;
export const SAVE_VERSION = 2;

const WALLS = [
  [7, 1], [7, 2], [7, 3], [7, 5], [7, 6],
  [10, 1], [10, 2], [10, 3], [10, 4],
  [5, 4], [5, 5], [5, 6],
  [9, 9], [9, 10], [14, 10], [15, 10],
];
const WATER = [[3, 8], [4, 8], [3, 9], [4, 9], [5, 9]];
const PATROL = [[28, 14], [29, 14], [29, 15], [28, 15], [27, 15], [27, 14]];

function randomFor(seed) {
  let value = seed >>> 0;
  return () => {
    value ^= value << 13; value ^= value >>> 17; value ^= value << 5;
    return (value >>> 0) / 4294967296;
  };
}

function distance(a, b) {
  return Math.abs(a.x - b.x) + Math.abs(a.y - b.y);
}

export function hasLineOfSight(map, from, to) {
  let x0 = from.x, y0 = from.y, x1 = to.x, y1 = to.y;
  const dx = Math.abs(x1 - x0), sx = x0 < x1 ? 1 : -1;
  const dy = -Math.abs(y1 - y0), sy = y0 < y1 ? 1 : -1;
  let error = dx + dy;
  while (!(x0 === x1 && y0 === y1)) {
    const twice = 2 * error;
    if (twice >= dy) { error += dy; x0 += sx; }
    if (twice <= dx) { error += dx; y0 += sy; }
    if (x0 === x1 && y0 === y1) return true;
    if (map[y0]?.[x0] === "#") return false;
  }
  return true;
}

export function evaluateDetection(state) {
  const monster = state.monster, player = state.player;
  if (!monster.alive) return { detected: false, reason: "none" };
  const range = distance(monster, player);
  const visual = range <= monster.sightRange && player.lantern > 0 &&
    hasLineOfSight(state.map, monster, player);
  if (visual) return { detected: true, reason: "visual" };
  if (range <= monster.hearingRange && player.noise >= monster.hearingThreshold) {
    return { detected: true, reason: "auditory" };
  }
  return { detected: false, reason: "none" };
}

function makeMap(seed) {
  const rng = randomFor(seed);
  const map = Array.from({ length: MAP_HEIGHT }, (_, y) =>
    Array.from({ length: MAP_WIDTH }, (_, x) =>
      x === 0 || y === 0 || x === MAP_WIDTH - 1 || y === MAP_HEIGHT - 1 ? "#" : "."));
  for (const [x, y] of WALLS) map[y][x] = "#";
  for (const [x, y] of [[22,5],[22,6],[22,7],[22,8],[25,20],[26,20],[27,20],[31,8],[32,8],[33,8],[34,8],[35,18],[35,19],[35,20]]) map[y][x] = "#";
  for (const [x, y] of WATER) map[y][x] = "~";
  const protectedCells = new Set([
    "2,2", "38,26", "28,14", "4,3", "6,10", "17,4", "17,11", "34,5", "34,24", "24,24", "10,22",
    "28,14", "29,14", "29,15", "28,15", "27,15", "27,14", "27,13",
  ]);
  const optionalWalls = [];
  for (let y = 2; y < MAP_HEIGHT - 2; y++) {
    for (let x = 2; x < MAP_WIDTH - 2; x++) {
      if (map[y][x] === "." && !protectedCells.has(`${x},${y}`) && rng() < 0.035) {
        map[y][x] = "#";
        optionalWalls.push([x, y]);
      }
    }
  }
  const required = [[2, 2], [38, 26], [28, 14], [4, 3], [6, 10], [17, 4], [17, 11], [34, 5], [34, 24], [24, 24], [10, 22]];
  const reachable = (target) => {
    const queue = [[2, 2]], seen = new Set(["2,2"]);
    for (let index = 0; index < queue.length; index++) {
      const [x, y] = queue[index];
      if (x === target[0] && y === target[1]) return true;
      for (const [dx, dy] of [[1,0],[-1,0],[0,1],[0,-1]]) {
        const nx = x + dx, ny = y + dy, key = `${nx},${ny}`;
        if (map[ny]?.[nx] === "." && !seen.has(key)) { seen.add(key); queue.push([nx, ny]); }
      }
    }
    return false;
  };
  if (required.some(target => !reachable(target))) {
    for (const [x, y] of optionalWalls) map[y][x] = ".";
  }
  const floor = Array.from({ length: MAP_HEIGHT }, () => Array(MAP_WIDTH).fill(0));
  for (let y = 1; y < MAP_HEIGHT - 1; y++) {
    for (let x = 1; x < MAP_WIDTH - 1; x++) floor[y][x] = Math.floor(rng() * 4);
  }
  return { map, floor };
}

export function createGameState(seed = 20261223) {
  const { map, floor } = makeMap(seed);
  return {
    version: SAVE_VERSION, seed, tick: 0, mode: "explore", gameOver: false,
    map, floor,
    player: {
      x: 2, y: 2, hp: 24, maxHp: 24, mana: 8, maxMana: 8, speed: 6,
      lantern: 1, noise: 0, status: { disoriented: 0, guard: 0 },
      cooldowns: { cinderPulse: 0 },
      inventory: { lesserMonsterCore: 0, lesserSpiritCoin: 0, glowstone: 0, fungalFibre: 0 },
      rank: "Normal", essences: 0,
    },
    monster: {
      id: "carnivorous-mandrake", name: "Carnivorous Mandrake",
      x: 28, y: 14, hp: 18, maxHp: 18, speed: 4, alive: true,
      sightRange: 5, hearingRange: 4, hearingThreshold: 3,
      patrolIndex: 0, sporeCooldown: 0,
    },
    resources: [
      { id: "glowstone-a", x: 4, y: 3, kind: "glowstone", amount: 2, collected: false },
      { id: "fungus-a", x: 6, y: 10, kind: "fungalFibre", amount: 2, collected: false },
      { id: "glowstone-b", x: 17, y: 4, kind: "glowstone", amount: 1, collected: false },
      { id: "fungus-b", x: 17, y: 11, kind: "fungalFibre", amount: 1, collected: false },
      { id: "glowstone-c", x: 34, y: 5, kind: "glowstone", amount: 2, collected: false },
      { id: "fungus-c", x: 34, y: 24, kind: "fungalFibre", amount: 2, collected: false },
      { id: "glowstone-d", x: 24, y: 24, kind: "glowstone", amount: 1, collected: false },
      { id: "fungus-d", x: 10, y: 22, kind: "fungalFibre", amount: 2, collected: false },
    ],
    decorations: [
      { x: 3, y: 5, kind: "mushroom" }, { x: 12, y: 3, kind: "mushroom" },
      { x: 16, y: 8, kind: "crystal" }, { x: 8, y: 11, kind: "mushroom" },
      { x: 3, y: 11, kind: "crystal" }, { x: 18, y: 2, kind: "mushroom" },
      { x: 8, y: 6, kind: "torch" }, { x: 16, y: 11, kind: "torch" },
      { x: 24, y: 6, kind: "mushroom" }, { x: 31, y: 11, kind: "crystal" },
      { x: 23, y: 23, kind: "torch" }, { x: 36, y: 22, kind: "mushroom" },
      { x: 10, y: 20, kind: "crystal" }, { x: 32, y: 25, kind: "torch" },
    ],
    exit: { x: 38, y: 26 },
    combat: null, actionCounter: 0, log: [],
    scofox: {
      name: "Scofox",
      messages: [{ from: "Scofox", text: "A compact survey, then. The stone is old, the air is damp, and something below the roots is listening. I would prefer you return with all your limbs." }],
      replies: [],
    },
    lootClaimed: false,
  };
}

function log(state, text) {
  state.log.unshift({ tick: state.tick, text });
  state.log = state.log.slice(0, 8);
}

function nextActionId(state) {
  state.actionCounter += 1;
  return `action-${state.actionCounter}`;
}

function stableTie(seed, id) {
  let hash = 2166136261;
  for (const char of `${seed}:${id}`) { hash ^= char.charCodeAt(0); hash = Math.imul(hash, 16777619); }
  return hash >>> 0;
}

function initiativeFor(state) {
  return ["player", state.monster.id].sort((a, b) => {
    const speedA = a === "player" ? state.player.speed : state.monster.speed;
    const speedB = b === "player" ? state.player.speed : state.monster.speed;
    return speedB - speedA || stableTie(state.seed, a) - stableTie(state.seed, b) || a.localeCompare(b);
  });
}

function damageMonster(state, amount, label) {
  const monster = state.monster;
  const before = monster.hp;
  monster.hp = Math.max(0, monster.hp - amount);
  log(state, `${label}: ${amount} damage (${before} → ${monster.hp}).`);
  if (monster.hp === 0) {
    monster.alive = false;
    state.player.inventory.lesserMonsterCore += 1;
    state.player.inventory.lesserSpiritCoin += 2;
    log(state, "The mandrake falls still. Adapted prototype loot collected: a lesser monster core and two lesser spirit coins.");
    finishCombat(state, "hostiles_defeated");
  }
}

function startCombat(state, trigger, opening = null) {
  if (state.combat || state.mode === "combat" || !state.monster.alive) return;
  const initiative = initiativeFor(state);
  let order = [...initiative];
  const committed = [];
  if (opening) {
    committed.push(opening.id);
    const pivot = initiative.indexOf(opening.actor);
    order = initiative.slice(pivot + 1).concat(initiative.slice(0, pivot + 1));
  }
  state.combat = {
    trigger, initiative, order, turnIndex: 0, round: 1,
    committedActionIds: committed, status: "active",
  };
  state.mode = "combat";
  log(state, trigger === "enemy_detected_player"
    ? "The mandrake detects you. Exploration pauses; tactical combat begins."
    : "Hostile action confirmed. Tactical combat begins; the opening action is already resolved.");
  if (opening) {
    if (opening.actor === "player") damageMonster(state, opening.damage, "Opening strike");
    else damagePlayer(state, opening.damage, "Opening tendril strike");
  }
  if (!state.combat || state.monster.hp <= 0 || state.player.hp <= 0) return;
  resolveAutomaticEnemyTurn(state);
}

function finishCombat(state, reason) {
  if (!state.combat) return;
  state.combat.status = "ended";
  state.combat.endReason = reason;
  state.mode = "explore";
  state.combat = null;
  if (reason === "hostiles_defeated") log(state, "Combat ended. The cave is quiet again.");
  if (reason === "player_defeated") { state.gameOver = true; log(state, "You have been defeated. Reload your last save to try again."); }
}

function damagePlayer(state, amount, label) {
  const player = state.player;
  const blocked = player.status.guard > 0 ? Math.min(3, amount) : 0;
  player.status.guard = 0;
  const actual = Math.max(0, amount - blocked);
  player.hp = Math.max(0, player.hp - actual);
  log(state, `${label}: ${actual} damage${blocked ? ` (${blocked} guarded)` : ""}. Health ${player.hp}/${player.maxHp}.`);
  if (player.hp === 0 && state.combat) finishCombat(state, "player_defeated");
}

function advanceTurn(state) {
  const combat = state.combat;
  if (!combat || combat.status !== "active") return;
  combat.turnIndex += 1;
  if (combat.turnIndex >= combat.order.length) {
    combat.round += 1; combat.turnIndex = 0;
    combat.order = combat.initiative.filter(id => id === "player" || state.monster.alive);
  }
  if (combat.order[combat.turnIndex] === "player" && state.player.status.disoriented > 0) {
    state.player.status.disoriented -= 1;
  }
  if (combat.order[combat.turnIndex] === "player" && state.player.cooldowns.cinderPulse > 0) {
    state.player.cooldowns.cinderPulse -= 1;
  }
}

function resolveAutomaticEnemyTurn(state) {
  let guard = 0;
  while (state.combat && state.combat.order[state.combat.turnIndex] === state.monster.id && guard++ < 3) {
    const player = state.player, monster = state.monster;
    if (!monster.alive) { finishCombat(state, "hostiles_defeated"); return; }
    const range = distance(player, monster);
    if (range <= 3 && monster.sporeCooldown === 0 && player.status.disoriented === 0) {
      player.status.disoriented = 2;
      monster.sporeCooldown = 2;
      log(state, "The mandrake releases disorienting spores. Your next attack is less reliable.");
    } else if (range <= 2) {
      damagePlayer(state, 5, "Vine-lash");
    } else {
      const dx = Math.sign(player.x - monster.x), dy = Math.sign(player.y - monster.y);
      const candidates = [{ x: monster.x + dx, y: monster.y }, { x: monster.x, y: monster.y + dy }];
      const next = candidates.find(p => state.map[p.y]?.[p.x] === "." && !(p.x === player.x && p.y === player.y));
      if (next) { monster.x = next.x; monster.y = next.y; log(state, "The mandrake drags its root mass closer."); }
    }
    if (monster.sporeCooldown > 0) monster.sporeCooldown -= 1;
    if (!state.combat) return;
    advanceTurn(state);
  }
}

export function beginDetectedCombat(state) {
  if (state.mode !== "explore") return false;
  const detection = evaluateDetection(state);
  if (!detection.detected) return false;
  startCombat(state, "enemy_detected_player");
  return true;
}

export function movePlayer(state, dx, dy) {
  if (state.mode !== "explore" || state.gameOver) return { ok: false, reason: "not_exploring" };
  if (Math.abs(dx) + Math.abs(dy) !== 1) return { ok: false, reason: "one_tile_only" };
  const x = state.player.x + dx, y = state.player.y + dy;
  if (state.map[y]?.[x] !== ".") return { ok: false, reason: "blocked" };
  state.player.x = x; state.player.y = y; state.player.noise = 1;
  state.tick += 1;
  if (beginDetectedCombat(state)) return { ok: true, combatStarted: true };
  return { ok: true, combatStarted: false };
}

export function collectNearbyResource(state) {
  if (state.mode !== "explore") return { ok: false, reason: "not_exploring" };
  const resource = state.resources.find(item => !item.collected &&
    Math.abs(item.x - state.player.x) + Math.abs(item.y - state.player.y) <= 1);
  if (!resource) return { ok: false, reason: "nothing_nearby" };
  resource.collected = true;
  state.player.inventory[resource.kind] += resource.amount;
  state.player.noise = 2;
  log(state, `Collected ${resource.amount} ${resource.kind === "glowstone" ? "glowstone" : "fungal fibre"}.`);
  return { ok: true, resource };
}

export function playerCombatAction(state, kind) {
  const combat = state.combat;
  if (!combat || state.mode !== "combat" || combat.order[combat.turnIndex] !== "player") {
    return { ok: false, reason: "not_player_turn" };
  }
  const id = nextActionId(state);
  if (combat.committedActionIds.includes(id)) return { ok: false, reason: "duplicate_action" };
  combat.committedActionIds.push(id);
  if (kind === "strike") {
    let damage = 5;
    if (state.player.status.disoriented > 0) damage = 3;
    damageMonster(state, damage, "Strike");
  } else if (kind === "cinder") {
    if (state.player.mana < 3 || state.player.cooldowns.cinderPulse > 0) {
      combat.committedActionIds.pop(); return { ok: false, reason: "ability_unavailable" };
    }
    state.player.mana -= 3; state.player.cooldowns.cinderPulse = 2;
    damageMonster(state, 7, "Cinder Pulse (PROJECT-SYSTEM original ability)");
  } else if (kind === "defend") {
    state.player.status.guard = 1;
    log(state, "You brace behind your guard. The next hostile hit is reduced.");
  } else if (kind.startsWith("move-")) {
    const deltas = { "move-up": [0,-1], "move-down": [0,1], "move-left": [-1,0], "move-right": [1,0] };
    const delta = deltas[kind];
    if (!delta) { combat.committedActionIds.pop(); return { ok: false, reason: "unknown_move" }; }
    const x = state.player.x + delta[0], y = state.player.y + delta[1];
    if (state.map[y]?.[x] !== "." || (x === state.monster.x && y === state.monster.y)) {
      combat.committedActionIds.pop(); return { ok: false, reason: "blocked" };
    }
    state.player.x = x; state.player.y = y;
    log(state, "You reposition one tile.");
  } else if (kind === "flee") {
    if (distance(state.player, state.exit) <= 3) {
      finishCombat(state, "player_escaped"); return { ok: true, escaped: true };
    }
    log(state, "The exit is too far to reach safely. You hold your ground.");
  } else {
    combat.committedActionIds.pop(); return { ok: false, reason: "unknown_action" };
  }
  if (!state.combat) return { ok: true, ended: true };
  advanceTurn(state);
  resolveAutomaticEnemyTurn(state);
  return { ok: true };
}

export function playerAttackFromExploration(state) {
  if (state.mode !== "explore" || !state.monster.alive) return { ok: false };
  const range = distance(state.player, state.monster);
  if (range > 1) return { ok: false, reason: "out_of_range" };
  const opening = { id: nextActionId(state), actor: "player", target: state.monster.id, kind: "melee", damage: 5 };
  startCombat(state, "player_attacked_hostile", opening);
  return { ok: true, combatStarted: true };
}

export function hostileHitFromExploration(state, damage = 5) {
  if (state.mode !== "explore" || !state.monster.alive) return { ok: false };
  if (!Number.isInteger(damage) || damage < 0 || damage > 20) return { ok: false, reason: "invalid_damage" };
  const opening = { id: nextActionId(state), actor: state.monster.id, target: "player", kind: "melee", damage };
  startCombat(state, "hostile_hit_player", opening);
  return { ok: true, combatStarted: true };
}

export function scofoxReply(state, text) {
  const message = String(text ?? "").trim().slice(0, 240);
  if (!message) return;
  state.scofox.replies.push(message);
  state.scofox.replies = state.scofox.replies.slice(-8);
  const lower = message.toLowerCase();
  let answer;
  if (/mandrake|monster|creature|enemy/.test(lower)) {
    answer = "The record describes a carnivorous mandrake that emerges from the ground, uses disorienting spores, and attacks with a vine-like appendage. This specimen's exact statistics are our adaptation, not a claim about a universal rank.";
  } else if (/map|where|exit|lost/.test(lower)) {
    answer = "The grotto now spans four times the old floor area. The exit lies in the far eastern chamber; southern and eastern rooms hold additional resources. Survey one chamber at a time and keep a clear retreat route.";
  } else if (/ability|essence|progress|level|power|rank/.test(lower)) {
    answer = "Do not mistake a larger map for permission to rush progression. Secure resources, study enemy behaviour, and earn advancement through meaningful encounters. The mandrake's statistics remain fixed; stronger equipment or abilities must be earned, not granted by hidden scaling.";
  } else if (/strategy|recommend|advice|combat|fight|tactics/.test(lower)) {
    answer = "Observe before engaging. Detection depends on sight, light and sound, not mere proximity. Preserve mana for a decisive ability, Guard when a hostile strike is imminent, and retreat toward a known route if the exchange turns against you.";
  } else if (/hurt|health|heal|danger/.test(lower)) {
    answer = "Your health is not a suggestion. Guard against the next strike, and do not confuse a short route with a safe one.";
  } else {
    answer = "I have recorded your observation. I am still watching the mandrake's behaviour; I would rather learn from one careful expedition than bury you under alerts.";
  }
  state.scofox.messages.push({ from: "You", text: message }, { from: "Scofox", text: answer });
  state.scofox.messages = state.scofox.messages.slice(-10);
}

export function serializeGame(state) {
  return JSON.stringify({ version: SAVE_VERSION, state });
}

export function restoreGame(serialized) {
  const data = JSON.parse(serialized);
  if (data.version !== SAVE_VERSION || data.state?.version !== SAVE_VERSION) {
    throw new Error("This save belongs to a different prototype version.");
  }
  const state = data.state;
  if (!Array.isArray(state.map) || state.map.length !== MAP_HEIGHT ||
      !state.player || !state.monster || !state.player.inventory) {
    throw new Error("Save data is incomplete or invalid.");
  }
  return state;
}

export function tickWorld(state) {
  if (state.mode !== "explore" || state.gameOver) return;
  state.tick += 1;
  state.player.noise = 0;
  if (state.tick % 2 === 0 && state.monster.alive) {
    state.monster.patrolIndex = (state.monster.patrolIndex + 1) % PATROL.length;
    const [mx, my] = PATROL[state.monster.patrolIndex];
    if (state.map[my][mx] === "." && !(mx === state.player.x && my === state.player.y)) {
      state.monster.x = mx; state.monster.y = my;
    }
  }
  beginDetectedCombat(state);
}
