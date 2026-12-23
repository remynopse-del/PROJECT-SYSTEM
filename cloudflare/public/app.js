const $=s=>document.querySelector(s);
const messagesEl=$("#messages"), sessionsEl=$("#sessions"), statusEl=$("#status");
let currentSession=null, busy=false;
function status(text,kind=""){statusEl.textContent=text;statusEl.className=kind;}
function node(tag,className,text){const el=document.createElement(tag);if(className)el.className=className;if(text!==undefined)el.textContent=text;return el;}
function addEvidence(container,evidence){if(!Array.isArray(evidence)||!evidence.length)return;const details=node("details","evidence");details.append(node("summary","evidence-summary","Retrieved knowledge ("+evidence.length+")"));for(const claim of evidence){const card=node("section","evidence-claim");card.append(node("div","evidence-meta",String(claim.classification||"unknown").replaceAll("_"," ").toUpperCase()+" · REVIEWED FOR RETRIEVAL"));card.append(node("p","evidence-claim-text",claim.text||""));if(claim.rationale)card.append(node("p","evidence-rationale",claim.rationale));const sources=Array.isArray(claim.sources)?claim.sources:[];for(const source of sources){const row=node("div","evidence-source");row.append(node("span","evidence-relation",String(source.relationship||"context").toUpperCase()));const title=source.title||"Untitled source";let safeUrl=null;try{const parsed=new URL(source.url);if(parsed.protocol==="https:"||parsed.protocol==="http:")safeUrl=parsed.href;}catch{}if(safeUrl){const link=node("a","evidence-link",title);link.href=safeUrl;link.target="_blank";link.rel="noopener noreferrer";row.append(link);}else row.append(node("span","evidence-link",title));const meta=[source.publisher,source.published_at].filter(Boolean).join(" · ");if(meta)row.append(node("small","evidence-source-meta",meta));if(source.locator)row.append(node("small","evidence-locator","Locator: "+source.locator));if(source.reviewed_assessment){row.append(node("span","evidence-review","INSPECTED: "+String(source.reviewed_assessment).toUpperCase()));if(source.review_rationale)row.append(node("small","evidence-review-rationale","Inspection: "+source.review_rationale));if(source.source_reviewed_by)row.append(node("small","evidence-reviewer","Reviewed by: "+source.source_reviewed_by));if(source.source_reviewed_at)row.append(node("small","evidence-review-date","Inspected: "+source.source_reviewed_at));}if(source.origin_id)row.append(node("small","evidence-origin","Evidence chain: "+source.origin_id));card.append(row);}details.append(card);}container.append(details);}
function addMessage(role,content,evidence=[]){const item=node("article","message "+role);item.append(node("div","message-role",role==="user"?"YOU":"SCOFOX"));item.append(node("div","message-content",content));if(role==="assistant")addEvidence(item,evidence);messagesEl.append(item);messagesEl.scrollTop=messagesEl.scrollHeight;}
function showWelcome(show){$("#welcome").hidden=!show;}
async function api(path,options={}){const response=await fetch(path,{...options,headers:{"content-type":"application/json",...(options.headers||{})},cache:"no-store"});let data={};try{data=await response.json();}catch{}if(!response.ok){if(response.status===401)throw new Error("Sign-in required. Open this app through Cloudflare Access.");throw new Error(data.error||"Request failed ("+response.status+")");}return data;}
async function loadSessions(){const data=await api("/v1/mobile/sessions");sessionsEl.replaceChildren();if(!data.sessions.length){sessionsEl.append(node("p","muted","No conversations yet."));return;}for(const session of data.sessions){const button=node("button","session-item",new Date(session.updated_at).toLocaleString());button.type="button";button.dataset.id=session.session_id;button.addEventListener("click",()=>openSession(session.session_id));sessionsEl.append(button);}}
async function openSession(id){if(busy)return;try{const data=await api("/v1/mobile/sessions/"+id);currentSession=id;messagesEl.replaceChildren();for(const message of data.messages)addMessage(message.role,message.content,message.evidence||[]);showWelcome(data.messages.length===0);document.querySelectorAll(".session-item").forEach(x=>x.classList.toggle("active",x.dataset.id===id));}catch(error){status(error.message,"error");}}
$("#new-chat").addEventListener("click",()=>{if(busy)return;currentSession=null;messagesEl.replaceChildren();showWelcome(true);document.querySelectorAll(".session-item").forEach(x=>x.classList.remove("active"));$("#message").focus();});
$("#chat-form").addEventListener("submit",async event=>{event.preventDefault();if(busy)return;const input=$("#message"),text=input.value.trim();if(!text)return;busy=true;$("#send").disabled=true;input.disabled=true;showWelcome(false);addMessage("user",text);input.value="";status("Scofox is thinking…");try{const data=await api("/v1/mobile/chat",{method:"POST",body:JSON.stringify({message:text,session_id:currentSession})});currentSession=data.session_id;addMessage("assistant",data.answer,data.evidence||[]);$("#quota").textContent=data.remaining_today+" messages remaining today";status("Connected","ok");await loadSessions();document.querySelectorAll(".session-item").forEach(x=>x.classList.toggle("active",x.dataset.id===currentSession));}catch(error){status(error.message,"error");addMessage("assistant","I couldn't complete that request: "+error.message);}finally{busy=false;$("#send").disabled=false;input.disabled=false;input.focus();}});
(async()=>{try{const me=await api("/v1/mobile/me");$("#identity").textContent=me.email;status("Secure connection","ok");await loadSessions();}catch(error){status(error.message,"error");$("#identity").textContent="Not signed in";}})();
if("serviceWorker"in navigator)navigator.serviceWorker.register("./service-worker.js",{scope:"./"}).catch(()=>{});


// Persistent world controls are deliberately separate from conversation state.
const worldsPanel = $("#worlds-panel");
const chatPanel = $(".chat-panel");
const worldList = $("#world-list");
const worldDetail = $("#world-detail");
let selectedWorld = null;
let worldsBusy = false;

function showWorlds(show) {
  worldsPanel.hidden = !show;
  chatPanel.hidden = show;
  if (show) loadWorlds();
}
$("#open-worlds").addEventListener("click", () => showWorlds(true));
$("#back-chat").addEventListener("click", () => showWorlds(false));
$("#refresh-worlds").addEventListener("click", () => loadWorlds());

function shortId(value) {
  return String(value || "").slice(0, 8);
}
function worldCard(world) {
  const card = node("article", "world-card");
  const heading = node("div", "world-card-heading");
  const name = world.snapshot?.world_name || ("World " + shortId(world.world_id));
  heading.append(node("h4", "", name));
  const statusText = String(world.status || "unknown");
  heading.append(node("span", "world-status " + statusText, statusText.toUpperCase()));
  card.append(heading);
  card.append(node("p", "world-meta", (world.snapshot?.location || "Unknown location") + " · Tick " + world.last_tick));
  card.append(node("p", "world-meta", "Updates " + Math.round(world.tick_interval_seconds / 60) + " min · Next: " + new Date(world.next_tick_at).toLocaleString()));
  if (world.last_error) card.append(node("p", "world-error", "Last error: " + world.last_error));
  const actions = node("div", "world-actions");
  const inspect = node("button", "secondary-button", "View history");
  inspect.type = "button";
  inspect.addEventListener("click", () => openWorld(world.world_id));
  actions.append(inspect);
  const control = node("button", "world-control", statusText === "active" ? "Pause" : "Resume");
  control.type = "button";
  control.addEventListener("click", () => changeWorldStatus(world.world_id, statusText === "active" ? "pause" : "resume"));
  actions.append(control);
  card.append(actions);
  return card;
}
async function loadWorlds() {
  if (worldsBusy) return;
  worldsBusy = true;
  worldList.replaceChildren(node("p", "muted", "Loading worlds…"));
  try {
    const result = await api("/v1/mobile/worlds");
    const worlds = Array.isArray(result.worlds) ? result.worlds : [];
    const detailed = await Promise.all(worlds.map(async item => {
      try { return await api("/v1/mobile/worlds/" + encodeURIComponent(item.world_id)); }
      catch { return item; }
    }));
    worldList.replaceChildren();
    if (!detailed.length) {
      worldList.append(node("p", "muted", "No worlds yet. Create one above; it will remain paused."));
    } else {
      detailed.forEach(world => worldList.append(worldCard(world)));
    }
    if (selectedWorld && !detailed.some(world => world.world_id === selectedWorld)) {
      selectedWorld = null;
      worldDetail.hidden = true;
    }
  } catch (error) {
    worldList.replaceChildren(node("p", "world-error", error.message));
  } finally {
    worldsBusy = false;
  }
}
async function changeWorldStatus(worldId, action) {
  try {
    await api("/v1/mobile/worlds/" + encodeURIComponent(worldId) + "/" + action, {method:"POST", body:"{}"});
    status(action === "resume" ? "World resumed" : "World paused", "ok");
    await loadWorlds();
  } catch (error) {
    status(error.message, "error");
  }
}
function editorField(form, labelText, name, value = "", type = "text", required = true) {
  const wrap = node("label", "editor-field");
  wrap.append(node("span", "", labelText));
  const input = node("input");
  input.name = name;
  input.type = type;
  input.value = String(value);
  if (required) input.required = true;
  if (type === "number") { input.step = "1"; input.inputMode = "numeric"; }
  wrap.append(input);
  form.append(wrap);
  return input;
}
function editorTags(value) {
  return String(value || "").split(",").map(item => item.trim()).filter(Boolean);
}
function renderWorldEditor(world) {
  const editor = node("section", "world-editor");
  const snapshot = world.snapshot || {};
  const editable = world.status === "paused";
  const heading = node("div", "world-editor-heading");
  heading.append(node("h4", "", "World authoring"));
  heading.append(node("span", "world-revision", "Revision " + (world.revision ?? 0)));
  editor.append(heading);
  const note = node("p", editable ? "form-note" : "world-error",
    editable ? "Edits are saved to this paused world. The deterministic runner owns time and tick advancement." :
      "Pause this world before editing. Existing content is shown read-only.");
  editor.append(note);
  const feedback = node("p", "editor-feedback");
  feedback.setAttribute("aria-live", "polite");
  editor.append(feedback);
  const saveSnapshot = async next => {
    if (!editable) return false;
    const buttons = editor.querySelectorAll("button[type=submit]");
    buttons.forEach(button => { button.disabled = true; });
    feedback.textContent = "Saving…";
    try {
      const result = await api("/v1/mobile/worlds/" + encodeURIComponent(world.world_id) + "/snapshot", {
        method: "PUT",
        body: JSON.stringify({ expected_revision: world.revision ?? 0, snapshot: next })
      });
      world.revision = result.revision;
      world.snapshot = result.snapshot;
      status("World authoring saved", "ok");
      await openWorld(world.world_id);
      return true;
    } catch (error) {
      feedback.textContent = error.message + (error.message.includes("changed") ? " Your form values have been kept. Reload the world only after copying any unsaved details." : "");
      feedback.className = "editor-feedback world-error";
      return false;
    } finally {
      buttons.forEach(button => { button.disabled = false; });
    }
  };
  const listSection = (title, items, idKey, describe, onRemove) => {
    const section = node("div", "editor-list-section");
    section.append(node("h5", "", title + " (" + items.length + ")"));
    if (!items.length) section.append(node("p", "muted", "None authored yet."));
    items.forEach((item, index) => {
      const row = node("div", "editor-record");
      row.append(node("span", "", describe(item)));
      if (editable) {
        const remove = node("button", "secondary-button editor-remove", "Remove");
        remove.type = "button";
        remove.addEventListener("click", async () => {
          const next = JSON.parse(JSON.stringify(snapshot));
          next[idKey].splice(index, 1);
          await saveSnapshot(next);
        });
        row.append(remove);
      }
      section.append(row);
    });
    editor.append(section);
  };
  listSection("Habitats", snapshot.habitats || [], "habitats",
    item => item.habitat_id + " · food " + item.food + " · water " + item.water + " · " + (item.species || []).length + " species");
  listSection("NPCs", snapshot.npcs || [], "npcs",
    item => item.profile.npc_id + " · " + item.profile.role + " · " + (item.goals || []).length + " authored goals");
  listSection("Encounter patterns", snapshot.encounter_patterns || [], "encounter_patterns",
    item => item.title + " · " + item.kind + " · weight " + item.base_weight);
  if (!editable) return editor;

  const habitatForm = node("form", "editor-form");
  habitatForm.append(node("h5", "", "Add habitat and optional starting species"));
  editorField(habitatForm, "Habitat ID", "habitat_id");
  editorField(habitatForm, "Food", "food", 100, "number");
  editorField(habitatForm, "Water", "water", 100, "number");
  editorField(habitatForm, "Season", "season", "temperate");
  editorField(habitatForm, "Species ID (optional)", "species_id", "", "text", false);
  editorField(habitatForm, "Initial population", "population", 10, "number", false);
  editorField(habitatForm, "Carrying capacity", "carrying_capacity", 100, "number", false);
  editorField(habitatForm, "Birth rate per 1000", "birth_rate_per_1000", 10, "number", false);
  editorField(habitatForm, "Mortality per 1000", "mortality_per_1000", 5, "number", false);
  const habitatSubmit = node("button", "world-control", "Add habitat");
  habitatSubmit.type = "submit"; habitatForm.append(habitatSubmit);
  habitatForm.addEventListener("submit", async event => {
    event.preventDefault();
    const d = new FormData(habitatForm), id = String(d.get("habitat_id")).trim();
    if ((snapshot.habitats || []).some(item => item.habitat_id === id)) { feedback.textContent = "That habitat ID already exists."; return; }
    const habitat = { habitat_id:id, food:Number(d.get("food")), water:Number(d.get("water")), season:String(d.get("season")).trim(), species:[] };
    const speciesId = String(d.get("species_id") || "").trim();
    if (speciesId) habitat.species.push({ species_id:speciesId, population:Number(d.get("population")), carrying_capacity:Number(d.get("carrying_capacity")), birth_rate_per_1000:Number(d.get("birth_rate_per_1000")), mortality_per_1000:Number(d.get("mortality_per_1000")), food_need:1, water_need:1 });
    const next = JSON.parse(JSON.stringify(snapshot)); next.habitats.push(habitat);
    await saveSnapshot(next);
  });
  editor.append(habitatForm);

  const npcForm = node("form", "editor-form");
  npcForm.append(node("h5", "", "Add NPC with an optional authored goal"));
  editorField(npcForm, "NPC ID", "npc_id");
  editorField(npcForm, "Role", "role");
  editorField(npcForm, "Faction ID (optional)", "faction_id", "", "text", false);
  editorField(npcForm, "NPC location", "npc_location", snapshot.location || "The Frontier");
  editorField(npcForm, "NPC context tags (comma-separated)", "npc_tags", "", "text", false);
  editorField(npcForm, "Goal ID (optional)", "goal_id", "", "text", false);
  editorField(npcForm, "Goal action", "goal_action", "", "text", false);
  editorField(npcForm, "Goal priority", "goal_priority", 1, "number", false);
  editorField(npcForm, "Goal required tags (comma-separated)", "goal_tags", "", "text", false);
  const npcSubmit = node("button", "world-control", "Add NPC");
  npcSubmit.type = "submit"; npcForm.append(npcSubmit);
  npcForm.addEventListener("submit", async event => {
    event.preventDefault();
    const d = new FormData(npcForm), id = String(d.get("npc_id")).trim(), goalId = String(d.get("goal_id") || "").trim(), goalAction = String(d.get("goal_action") || "").trim();
    if ((snapshot.npcs || []).some(item => item.profile.npc_id === id)) { feedback.textContent = "That NPC ID already exists."; return; }
    if (Boolean(goalId) !== Boolean(goalAction)) { feedback.textContent = "Provide both goal ID and goal action, or leave both blank."; return; }
    const npc = { profile:{ npc_id:id, role:String(d.get("role")).trim(), faction_id:String(d.get("faction_id") || "").trim() || null, traits:[], memories:[] },
      context:{ tick:Math.max(0,snapshot.tick), hour:snapshot.hour, location:String(d.get("npc_location")).trim(), tags:editorTags(d.get("npc_tags")), faction_orders:[], known_facts:[], health_ratio:1, needs:{} }, goals:[] };
    if (goalId) npc.goals.push({ goal_id:goalId, action:goalAction, priority:Number(d.get("goal_priority")), required_tags:editorTags(d.get("goal_tags")), forbidden_tags:[], required_orders:[], required_facts:[], min_health_ratio:0, max_health_ratio:1, need_thresholds:{}, active_hours:null, target:null });
    const next = JSON.parse(JSON.stringify(snapshot)); next.npcs.push(npc);
    await saveSnapshot(next);
  });
  editor.append(npcForm);

  const encounterForm = node("form", "editor-form");
  encounterForm.append(node("h5", "", "Add encounter pattern"));
  editorField(encounterForm, "Encounter ID", "encounter_id");
  editorField(encounterForm, "Title", "title");
  editorField(encounterForm, "Kind", "kind", "social");
  editorField(encounterForm, "Required any tags (comma-separated)", "required_any", "", "text", false);
  editorField(encounterForm, "Causal tags (comma-separated)", "causal_tags", "", "text", false);
  editorField(encounterForm, "Forbidden tags (comma-separated)", "forbidden_tags", "", "text", false);
  editorField(encounterForm, "Base weight", "base_weight", 1, "number");
  editorField(encounterForm, "Cooldown ticks", "cooldown_ticks", 0, "number");
  const encounterSubmit = node("button", "world-control", "Add encounter");
  encounterSubmit.type = "submit"; encounterForm.append(encounterSubmit);
  encounterForm.addEventListener("submit", async event => {
    event.preventDefault();
    const d = new FormData(encounterForm), id = String(d.get("encounter_id")).trim();
    if ((snapshot.encounter_patterns || []).some(item => item.encounter_id === id)) { feedback.textContent = "That encounter ID already exists."; return; }
    const next = JSON.parse(JSON.stringify(snapshot));
    next.encounter_patterns.push({ encounter_id:id, title:String(d.get("title")).trim(), kind:String(d.get("kind")).trim(),
      required_any:editorTags(d.get("required_any")), causal_tags:editorTags(d.get("causal_tags")), forbidden_tags:editorTags(d.get("forbidden_tags")),
      active_hours:null, base_weight:Number(d.get("base_weight")), cooldown_ticks:Number(d.get("cooldown_ticks")), payload:{} });
    await saveSnapshot(next);
  });
  editor.append(encounterForm);

  const tagsForm = node("form", "editor-form");
  tagsForm.append(node("h5", "", "World context tags"));
  const category = node("select");
  category.name = "category";
  [["environment_tags","Environment"],["nearby_activity_tags","Nearby activity"],["faction_tags","Faction"],["threat_tags","Threat"]].forEach(([value,label]) => { const option=node("option","",label); option.value=value; category.append(option); });
  const categoryLabel = node("label","editor-field"); categoryLabel.append(node("span","","Tag category"),category); tagsForm.append(categoryLabel);
  editorField(tagsForm, "Tags (comma-separated)", "tags", "", "text", false);
  const tagsSubmit=node("button","world-control","Add tags");tagsSubmit.type="submit";tagsForm.append(tagsSubmit);
  tagsForm.addEventListener("submit",async event=>{event.preventDefault();const d=new FormData(tagsForm),key=String(d.get("category")),values=editorTags(d.get("tags"));const next=JSON.parse(JSON.stringify(snapshot));next[key]=[...new Set([...(next[key]||[]),...values])];await saveSnapshot(next);});
  editor.append(tagsForm);
  return editor;
}


function renderActionQueue(world, actions) {
  const section = node("section", "action-queue");
  section.append(node("h4", "", "Player context queue"));
  section.append(node("p", "world-meta", "Recent signals · newest first"));
  section.append(node("p", "form-note",
    "Submit short context tags for the next world tick. These influence existing NPC and encounter context rules only; they do not move the player or perform combat, inventory, or quest actions."));
  const list = node("div", "action-list");
  if (!actions.length) list.append(node("p", "muted", "No queued or recent player context signals."));
  for (const action of actions) {
    const row = node("article", "action-record");
    const tags = Array.isArray(action.tags) ? action.tags.join(", ") : "";
    row.append(node("strong", "", tags || "Context signal"));
    const state = String(action.status || "unknown").toUpperCase();
    row.append(node("span", "action-status " + String(action.status || ""), state));
    row.append(node("small", "", "Sequence " + action.sequence + " · " + new Date(action.created_at).toLocaleString() +
      (action.consumed_tick === null || action.consumed_tick === undefined ? "" : " · consumed on tick " + action.consumed_tick)));
    list.append(row);
  }
  section.append(list);
  const form = node("form", "action-form");
  const label = node("label", "editor-field");
  label.append(node("span", "", "Context tags (comma-separated, lowercase)"));
  const input = node("input");
  input.name = "tags";
  let idempotencyKey = crypto.randomUUID();
  input.placeholder = "player:observed_tracks, location:old_road";
  input.maxLength = 520;
  input.autocomplete = "off";
  input.required = true;
  label.append(input);
  form.append(label);
  const submit = node("button", "world-control", "Queue for next tick");
  submit.type = "submit";
  form.append(submit);
  const feedback = node("p", "editor-feedback");
  feedback.setAttribute("aria-live", "polite");
  form.append(feedback);
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const tags = editorTags(input.value);
    if (!tags.length || tags.length > 8 || tags.some(tag => !/^[a-z0-9:_-]{1,64}$/.test(tag)) ||
        new Set(tags).size !== tags.length) {
      feedback.textContent = "Use 1–8 unique tags, each 1–64 characters: lowercase letters, numbers, colon, underscore, or hyphen.";
      feedback.className = "editor-feedback world-error";
      return;
    }
    submit.disabled = true;
    feedback.textContent = "Submitting…";
    try {
      await api("/v1/mobile/worlds/" + encodeURIComponent(world.world_id) + "/actions", {
        method: "POST",
        body: JSON.stringify({ idempotency_key: idempotencyKey, tags })
      });
      status("Player context queued", "ok");
      idempotencyKey = crypto.randomUUID();
      await openWorld(world.world_id);
    } catch (error) {
      feedback.textContent = error.message;
      feedback.className = "editor-feedback world-error";
    } finally {
      submit.disabled = false;
    }
  });
  section.append(form);
  return section;
}

async function openWorld(worldId) {
  selectedWorld = worldId;
  worldDetail.hidden = false;
  worldDetail.replaceChildren(node("p", "muted", "Loading event history…"));
  try {
    const [world, history, actionData] = await Promise.all([
      api("/v1/mobile/worlds/" + encodeURIComponent(worldId)),
      api("/v1/mobile/worlds/" + encodeURIComponent(worldId) + "/events?limit=20"),
      api("/v1/mobile/worlds/" + encodeURIComponent(worldId) + "/actions?limit=20")
    ]);
    worldDetail.replaceChildren();
    const title = node("h3", "", world.snapshot?.world_name || ("World " + shortId(worldId)));
    worldDetail.append(title);
    worldDetail.append(node("p", "world-meta", world.snapshot?.location + " · " + world.status + " · Last tick " + world.last_tick));
    worldDetail.append(node("p", "world-meta", "Event-chain head: " + shortId(world.last_event_hash)));
    worldDetail.append(renderWorldEditor(world));
    worldDetail.append(renderActionQueue(world, Array.isArray(actionData.actions) ? actionData.actions : []));
    const heading = node("h4", "", "Recent tick history");
    worldDetail.append(heading);
    const events = Array.isArray(history.events) ? history.events : [];
    if (!events.length) {
      worldDetail.append(node("p", "muted", "No ticks recorded. This is normal for a newly created or paused world."));
    } else {
      for (const event of events) {
        const row = node("article", "world-event");
        row.append(node("strong", "", "Tick " + event.tick));
        row.append(node("small", "", new Date(event.created_at).toLocaleString()));
        const report = event.report || {};
        const encounter = report.encounter;
        row.append(node("p", "", encounter ? ("Encounter: " + (encounter.title || encounter.encounter_id || "An encounter occurred")) : "Quiet tick · no encounter"));
        const consumed = Array.isArray(report.consumed_actions) ? report.consumed_actions : [];
        if (consumed.length) {
          const used = consumed.map(action => (Array.isArray(action.tags) ? action.tags.join(", ") : action.action_id)).join(" · ");
          row.append(node("p", "world-meta", "Player context consumed: " + used));
        }
        const decisions = Array.isArray(report.npc_decisions) ? report.npc_decisions : [];
        if (decisions.length) {
          const decisionList = node("ul", "world-decisions");
          for (const decision of decisions.slice(0, 12)) {
            const target = decision.target ? (" → " + decision.target) : "";
            decisionList.append(node("li", "", (decision.npc_id || "NPC") + ": " + (decision.action || "idle") + target));
          }
          row.append(decisionList);
          if (decisions.length > 12) row.append(node("small", "world-meta", (decisions.length - 12) + " more NPC decisions"));
        }
        row.append(node("small", "world-hash", "Event " + shortId(event.event_hash) + " · State " + shortId(event.state_hash)));
        worldDetail.append(row);
      }
    }
  } catch (error) {
    worldDetail.replaceChildren(node("p", "world-error", error.message));
  }
}
$("#world-create-form").addEventListener("submit", async event => {
  event.preventDefault();
  const form = event.currentTarget;
  const data = new FormData(form);
  const name = String(data.get("name") || "").trim();
  const location = String(data.get("location") || "").trim();
  const seed = Number(data.get("seed"));
  const interval = Number(data.get("interval"));
  if (!name || !location || !Number.isSafeInteger(seed) || !Number.isInteger(interval)) return;
  const button = $("#create-world");
  button.disabled = true;
  try {
    await api("/v1/mobile/worlds", {
      method: "POST",
      body: JSON.stringify({
        tick_interval_seconds: interval,
        snapshot: {
          schema_version: 1, world_seed: seed, tick: -1, hour: 7,
          location, world_name: name,
          habitats: [], npcs: [], encounter_patterns: [],
          environment_tags: [], player_action_tags: [], nearby_activity_tags: [],
          faction_tags: [], threat_tags: [], recent_encounters: {},
          seasonal_growth_per_1000: 0
        }
      })
    });
    status("World created and paused", "ok");
    form.reset();
    $("#world-location").value = "The Frontier";
    $("#world-seed").value = "42";
    $("#world-interval").value = "3600";
    await loadWorlds();
  } catch (error) {
    status(error.message, "error");
  } finally {
    button.disabled = false;
  }
});
