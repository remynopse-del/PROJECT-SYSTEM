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
async function openWorld(worldId) {
  selectedWorld = worldId;
  worldDetail.hidden = false;
  worldDetail.replaceChildren(node("p", "muted", "Loading event history…"));
  try {
    const [world, history] = await Promise.all([
      api("/v1/mobile/worlds/" + encodeURIComponent(worldId)),
      api("/v1/mobile/worlds/" + encodeURIComponent(worldId) + "/events?limit=20")
    ]);
    worldDetail.replaceChildren();
    const title = node("h3", "", world.snapshot?.world_name || ("World " + shortId(worldId)));
    worldDetail.append(title);
    worldDetail.append(node("p", "world-meta", world.snapshot?.location + " · " + world.status + " · Last tick " + world.last_tick));
    worldDetail.append(node("p", "world-meta", "Event-chain head: " + shortId(world.last_event_hash)));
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
