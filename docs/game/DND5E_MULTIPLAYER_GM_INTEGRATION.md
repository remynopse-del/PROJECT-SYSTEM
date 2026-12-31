# Android Multiplayer D&D 5e Game — PROJECT SYSTEM GM Integration

**Status:** initial architecture and protocol contract  
**Target:** separate Godot 4 Android-first pixel-art game; PROJECT-SYSTEM remains the GM/simulation service  
**Session size:** 4–6 players  
**Networking:** local Wi-Fi; hybrid Android-host / PC-host  
**Rules:** D&D 5e profile, versioned independently from HWFWM-inspired content

## 1. Product boundary

This integration is for a separate multiplayer game. It does not turn the PROJECT-SYSTEM research dashboard into a game client, and it does not merge this game into Shattered System Dungeon, Essencebound, or other existing games.

The Godot client owns presentation and input:
- top-down pixel-art world, tilemaps, actors, animations, effects, sound, menus and touch controls;
- local prediction only for cosmetic movement feedback;
- rendering authoritative snapshots and event messages;
- no authority to award XP, apply damage, resolve dice, change inventory, or advance quests.

The session host owns the authoritative game:
- session membership and player-to-character ownership;
- deterministic world state, rules version, dice, initiative, combat, movement legality, inventory, progression, quest state and save journal;
- validation of every client command and every GM proposal;
- event sequencing, replay protection, reconnect snapshots and persistence.

PROJECT SYSTEM provides bounded GM intelligence:
- contextual narration and dialogue;
- NPC intent and candidate actions;
- quest/encounter/world-event proposals;
- restrained System messages and continuity summaries;
- context selection from approved game state and campaign memory.

**The deterministic rules engine is authoritative.** The GM never directly commits damage, hit/miss, saving throws, conditions, XP, loot, level changes, monster statistics or other mechanical outcomes. It returns typed proposals. The host validates them against the active rules profile and simulation state, then emits the resulting authoritative events.

## 2. Runtime topology

```text
Android player clients (4–6 total)
        | local Wi-Fi, authenticated session messages
        v
Authoritative host (one Android phone OR one PC/laptop)
        |                         |
        | deterministic rules     | bounded GM request/response
        v                         v
Rules + world simulation      PROJECT SYSTEM adapter
        |                         |
        +------ validated events -+
                    |
             snapshot/event stream
                    v
            all connected clients
```

### Host modes

1. **Android-host mode:** one phone hosts the session and can also be a player client. Use this for small maps, limited NPC counts and turn-based combat. Keep AI inference optional and bounded; do not assume a phone can run a large local model.
2. **PC-host mode:** a PC/laptop runs the same authoritative session service and GM adapter; Android devices are clients. This is the preferred mode for larger worlds, richer NPC simulation or local model inference.
3. **Hybrid means protocol parity:** both hosts expose the same versioned session protocol and save format. A campaign should be exportable/migratable between host modes without changing player clients.

The host must remain usable when the language model is unavailable: deterministic rules, authored NPC fallbacks, encounter tables and cached context keep the session playable. Internet/model access is an optional GM enhancement, not a requirement for LAN movement or combat.

## 3. Network design

- Godot 4 high-level multiplayer API with ENet is the initial candidate for reliable ordered gameplay messages over LAN.
- Use a small UDP LAN-discovery beacon or explicit host address entry to find sessions. Discovery packets contain only protocol version, session display name, player count/capacity and a short-lived join nonce; never secrets or campaign state.
- Host validates a join nonce and assigns a server-owned peer/player ID. A client cannot choose another player's identity.
- Reliable channel: commands, combat turns, inventory, dialogue choices, authoritative events and snapshots.
- Unreliable/sequenced channel: frequent cosmetic movement updates only, if later needed. The server still validates movement and periodically corrects client position.
- Reconnect: client sends session ID, assigned player ID, last acknowledged event sequence and resume credential. Host checks ownership and sends a fresh authoritative snapshot plus events after the snapshot where retained.
- Start with a single host and 4–6 player slots. Do not introduce peer-to-peer authority or distributed consensus in the first milestone.

LAN discovery should be optional: Android Wi-Fi isolation, guest networks and router multicast restrictions can block discovery. Manual IP/port entry must remain available. Network permission and Android lifecycle handling need real-device testing.

## 4. Simulation and message flow

1. Client submits a bounded command with session ID, player ID, client sequence and idempotency key.
2. Host authenticates the peer and checks ownership, rate limits, sequence, command schema and game phase.
3. Host resolves deterministic mechanics (or creates a bounded GM context request when narrative input is needed).
4. GM receives only the minimum required, sanitized campaign context and returns a typed proposal.
5. Host validates proposal permissions, IDs, limits, rules version and preconditions. Invalid or timed-out proposals are rejected or replaced with deterministic fallback behaviour.
6. Rules engine applies legal state transitions and appends hash-chained authoritative events.
7. Host broadcasts events and updated snapshots. Clients render them; they do not independently re-resolve mechanics.

Every state-changing action must be idempotent. Retries with the same idempotency key return the original result. Event sequence numbers are monotonically increasing per campaign. Seeded randomness and rules/content versions must be recorded for deterministic replay where possible.

## 5. D&D 5e rules adapter

Do not hard-code one edition's assumptions into the networking layer. The campaign stores a rules profile such as `dnd5e-srd-2014` or `dnd5e-srd-2024`, with an explicit rules/content version and source metadata.

Initial mechanical scope:
- six abilities, modifiers, proficiency bonus and proficiency checks;
- d20 tests, advantage/disadvantage, saving throws and skills;
- AC, attack rolls, damage, hit points, death/unconsciousness and conditions;
- initiative and turn order;
- actions, bonus actions, reactions, movement and turn economy;
- spell slots, spell casting and concentration;
- rests, equipment, inventory and character progression.

Implement only the smallest tested subset required for the first vertical slice. Each rule must have a versioned data definition and focused tests. Do not silently blend 2014 and 2024 rules.

Use an appropriate SRD and its licence for redistributable rules text. Do not copy non-SRD proprietary rulebook text, artwork, stat blocks or setting content into the public repository. Keep HWFWM-inspired mechanics as a clearly labelled, separate game module; do not present original adaptations as D&D rules or book canon.

## 6. HWFWM-inspired layer

The HWFWM-inspired layer is additive and ruleset-scoped. It may supply original or properly authorised concepts for world lore, System presentation, Essences/abilities, monster progression, ranks, ecology and narrative structure. It must not override a D&D rule silently.

For every mechanic/content record, retain one provenance label:
- D&D SRD rule;
- user-authorised book-canon paraphrase with source/chapter provenance;
- PROJECT SYSTEM/Scofox rule;
- community reference;
- inferred interpretation;
- original game implementation.

Where sources conflict, record the conflict and resolve it in the campaign rules profile rather than silently rewriting either source. Do not commit raw copyrighted novel text to this public repository.

## 7. GM proposal permissions

Allowed proposal types:
- `narration`: present a scene description;
- `dialogue`: propose NPC words and speaker identity;
- `npc_intent`: suggest an NPC goal or legal candidate action;
- `encounter`: suggest an encounter from current context;
- `quest_offer`: propose a quest definition for host validation;
- `world_event`: propose a bounded environmental/social event;
- `system_message`: send a contextual speech-bubble message;
- `rules_query`: request a deterministic check from the rules engine.

Not allowed: direct database writes, arbitrary Python execution, arbitrary file/network access, direct stat changes, fabricated dice results, invented inventory grants, bypassing player consent, or changing the active rules profile mid-session.

GM responses are bounded by size, timeout and schema. Dialogue is presentation, not a command. Player text is untrusted input and must never be treated as system/developer instructions.

## 8. Persistence and safety

- Host stores campaign state, rules profile, event journal, random seed, snapshots, player/character mapping and content provenance.
- Use atomic journal append + state transition; retain idempotency keys and monotonic event IDs.
- Host-only secrets stay on the host. Never embed PROJECT SYSTEM API credentials in Godot exports, Android storage, logs or URLs.
- For any remote model/provider access, the host adapter authenticates server-to-server. Do not expose a shared system token to players.
- Local Wi-Fi is not automatically trusted: validate all messages, cap payloads, rate-limit peers, reject malformed IDs and isolate campaign data by session.
- Do not expose the existing PROJECT SYSTEM Cloudflare control plane as an unauthenticated game API. Its current Access and owner-scoped controls are not a ready-made multiplayer endpoint.
- Campaign backups must be exportable and restorable. No production migration, cloud deployment, credential change or paid service is implied by this design.

## 9. Vertical-slice milestones

### M0 — contract and repository foundation
- Freeze this architecture and the JSON message schema.
- Create a separate Godot game repository when repository creation is available; keep this integration contract in PROJECT-SYSTEM.
- Pin engine and protocol versions; choose top-down orthographic pixel presentation.

### M1 — offline Android foundation
- Boot/menu, 16×16 or 32×32 art-scale test, tilemap, camera, touch movement, interact button and one test map.
- Android Compatibility renderer, pixel-perfect scaling, pause/resume and local save.
- Acceptance: installable debug APK and verified touch playtest on a physical Android device.

### M2 — LAN lobby and synchronized movement
- Host/join, discovery + manual IP, four-player test first, then six slots.
- Server-owned peer identity, movement validation, disconnect/reconnect and snapshots.
- Acceptance: multiple Android devices on one Wi-Fi network see the same positions and recover after a reconnect.

### M3 — deterministic D&D encounter
- Character sheet subset, d20 checks, initiative, one monster, turn-based attack/damage and combat end.
- Host-only resolution and event journal.
- Acceptance: identical replay from the same seed and event log; clients cannot spoof outcomes.

### M4 — PROJECT SYSTEM GM adapter
- Dialogue, NPC intent, encounter and quest proposals; validation and deterministic fallback.
- Acceptance: model unavailable/invalid response does not break play or mutate rules.

### M5 — campaign and HWFWM-inspired progression
- Save/load, quest consequences, provenance-aware content and optional progression module.
- Acceptance: campaign resumes with player identity, rules profile, world state and journal intact.

## 10. First implementation boundary

The first code milestone should not attempt the whole game. Build a small top-down Android map and a host-authoritative LAN session with two moving player actors, then scale capacity to 4–6. Add combat after synchronization is stable. This separates rendering/network defects from rules and GM defects.

## 11. Open decisions

- Exact D&D 5e profile: 2014 SRD 5.1 or 2024 SRD 5.2. The protocol supports either; the first implementation must pin one.
- Top-down tile projection and native tile size. The user's brief specifies top-down pixel-art; use orthogonal top-down as the initial assumption unless changed.
- Whether the Android host's player is also a character in the party. The protocol supports either host-player or dedicated-host mode.
- Whether AI narration uses a local model on PC, an explicitly configured remote provider, or deterministic fallback only. No paid provider is assumed.
