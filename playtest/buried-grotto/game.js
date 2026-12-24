import {
  MAP_WIDTH, MAP_HEIGHT, TILE_SIZE, createGameState, movePlayer,
  collectNearbyResource, playerCombatAction, playerAttackFromExploration,
  scofoxReply, serializeGame, restoreGame, tickWorld,
} from "./core.js";

const canvas = document.querySelector("#world");
const ctx = canvas.getContext("2d");
const state = createGameState();
const tile = TILE_SIZE;
const width = MAP_WIDTH * tile, height = MAP_HEIGHT * tile;
let lastUiSignature = "";

function rect(x,y,w,h,color){ctx.fillStyle=color;ctx.fillRect(x,y,w,h)}
function text(value,x,y,color="#e8e0cd",font="12px system-ui"){ctx.fillStyle=color;ctx.font=font;ctx.fillText(value,x,y)}
function tileAt(x,y){return state.map[y]?.[x] ?? "#"}

function drawFloor(x,y){
  const variant=state.floor[y][x];
  const colors=["#694a36","#76523a","#604635","#805a3d"];
  const base=colors[variant];
  rect(x*tile,y*tile,tile,tile,base);
  rect(x*tile+1,y*tile+1,30,30,"#d59a6330");
  rect(x*tile,y*tile+29,tile,3,"#2a211c55");
  const seed=(x*73+y*131+state.seed)>>>0;
  for(let i=0;i<8;i++){
    const px=x*tile+3+((seed>>(i*3%24))&25), py=y*tile+3+((seed>>(i*5%24))&24);
    const color=i%3===0?"#b47b4b55":i%3===1?"#38282055":"#d2a06a35";
    rect(px,py,i%2?2:3,2,color);
  }
  if((x+y)%3===0){rect(x*tile+5,y*tile+12,8,2,"#a67a4e55");rect(x*tile+18,y*tile+22,7,2,"#35261f55");}
  // Small, seeded stone flecks and worn seams make the floor read as hand-laid cave earth.
  if((seed%5)===0){rect(x*tile+5+(seed%17),y*tile+7+((seed>>>5)%18),4,3,"#30251e88");rect(x*tile+6+(seed%17),y*tile+7+((seed>>>5)%18),2,1,"#c08a5b66");}
  if((seed%7)===0){rect(x*tile+2,y*tile+27,9,2,"#3c2a2255");rect(x*tile+22,y*tile+3,7,2,"#d6a16b22");}
  rect(x*tile+1,y*tile+1,30,1,"#d6a16b22");
}
function drawWall(x,y){
  rect(x*tile,y*tile,tile,tile,"#211e1b");
  rect(x*tile+1,y*tile+1,30,13,"#594537");
  rect(x*tile+2,y*tile+15,28,14,"#3f342d");
  rect(x*tile+4,y*tile+3,10,2,"#8a6849");
  rect(x*tile+17,y*tile+17,10,2,"#70513b");
  rect(x*tile+15,y*tile+1,2,13,"#2b241f");
  rect(x*tile+1,y*tile+14,30,2,"#2a211c");
  rect(x*tile+3,y*tile+25,8,3,"#6b4c38");
  rect(x*tile+23,y*tile+4,5,4,"#302720");
  const seed=(x*97+y*193+state.seed)>>>0;
  // Sparse moss and mineral seams are deterministic, so the same seed keeps the same art.
  if(seed%4===0){rect(x*tile+2,y*tile+12,5,3,"#405a3d");rect(x*tile+3,y*tile+15,3,4,"#526b43");rect(x*tile+5,y*tile+17,2,2,"#78915a");}
  if(seed%6===0){rect(x*tile+21,y*tile+7,2,7,"#9b7650");rect(x*tile+20,y*tile+13,4,2,"#76583f");}
  if(seed%9===0){rect(x*tile+8,y*tile+22,7,2,"#28231e");rect(x*tile+12,y*tile+23,2,4,"#28231e");}
}
function drawWater(x,y,time){
  rect(x*tile,y*tile,tile,tile,"#1d4545");
  rect(x*tile+3,y*tile+5,11,3,"#4f8e83");
  rect(x*tile+17,y*tile+19,9,2,"#3c7770");
  rect(x*tile+((Math.floor(time/450)+x*3)%22)+3,y*tile+12,4,2,"#a1d0a0");
  rect(x*tile+5,y*tile+25,8,2,"#315e58");
}
function drawResource(item,time){
  if(item.collected)return;
  const cx=item.x*tile+16,cy=item.y*tile+16;
  const glow=ctx.createRadialGradient(cx,cy,1,cx,cy,17);
  glow.addColorStop(0,item.kind==="glowstone"?"#e9df9b66":"#9ac47b44");
  glow.addColorStop(1,"#00000000");
  ctx.fillStyle=glow;ctx.fillRect(cx-18,cy-18,36,36);
  if(item.kind==="glowstone"){
    rect(cx-5,cy-8,10,16,"#b5b99a");rect(cx-3,cy-11,6,18,"#e1dfae");
    rect(cx-1,cy-7,3,9,"#fff2c4");rect(cx-7,cy+5,14,3,"#69796b");
  }else{
    rect(cx-6,cy-5,12,11,"#718b56");rect(cx-4,cy-10,4,8,"#b4c78b");
    rect(cx+1,cy-9,5,7,"#d4c28b");rect(cx-8,cy+5,16,3,"#405b43");
  }
}
function drawDecoration(item,time){
  const x=item.x*tile,y=item.y*tile;
  if(item.kind==="mushroom"){
    const sway=Math.sin(time/420+item.x*2)*1.2;
    rect(x+14,y+16+sway,4,10,"#a18b70");rect(x+10+sway,y+13,12,5,"#a94f3e");
    rect(x+12+sway,y+11,8,3,"#d77c4f");rect(x+13+sway,y+13,2,2,"#f7d7a1");
    rect(x+9+sway,y+15,3,2,"#7d392f");rect(x+20+sway,y+15,3,2,"#7d392f");
    if(Math.sin(time/700+item.x)>0.65){rect(x+7,y+7,2,2,"#d4d6a477");rect(x+23,y+9,2,2,"#d4d6a477");}
  }else if(item.kind==="torch"){
    const flicker=Math.sin(time/83+item.x*4)*2;
    rect(x+14,y+12,4,15,"#6a4430");rect(x+11,y+21,10,4,"#3b3027");
    rect(x+13,y+6+flicker,6,8,"#e18a3e");rect(x+14,y+4+flicker,4,7,"#ffd47a");
    rect(x+15,y+7+flicker,2,4,"#fff0b1");
  }else{
    const pulse=0.7+Math.sin(time/500+item.x)*.2;
    const g=ctx.createRadialGradient(x+16,y+16,1,x+16,y+16,22);
    g.addColorStop(0,`rgba(94,220,190,${pulse*.5})`);g.addColorStop(1,"#00000000");
    ctx.fillStyle=g;ctx.fillRect(x-6,y-6,tile+12,tile+12);
    rect(x+13,y+8,6,17,"#4b9b8d");rect(x+10,y+13,12,7,"#8ddac0");
    rect(x+14,y+11,4,10,"#e1f6cf");rect(x+8,y+18,3,3,"#4c8e7a");
  }
}
function drawExit(){
  const x=state.exit.x*tile,y=state.exit.y*tile;
  rect(x+5,y+4,22,25,"#242b29");rect(x+8,y+7,16,19,"#c39b5e");
  rect(x+11,y+10,10,16,"#1d2c2c");rect(x+14,y+16,3,3,"#dfc77d");
}
function drawPlayer(time){
  const x=state.player.x*tile,y=state.player.y*tile;
  const breath=Math.sin(time/310)*.65;
  const bob=Math.sin(time/190)*.8;
  rect(x+7,y+24,18,5,"#120f0d88");
  rect(x+10,y+17+bob,5,11,"#46342e");rect(x+18,y+17+bob,5,11,"#46342e");
  rect(x+8,y+12+bob,16,13,"#465b54");rect(x+10,y+15+bob,12,10,"#59796a");
  rect(x+7,y+14+bob,5,9,"#7b4f69");rect(x+20,y+14+bob,5,9,"#7b4f69");
  rect(x+10,y+7+bob+breath,12,10,"#d19a70");rect(x+9,y+4+bob,14,7,"#503c4d");
  rect(x+11,y+2+bob,10,5,"#6f4a68");rect(x+13,y+9+bob,2,2,"#241e20");rect(x+19,y+9+bob,2,2,"#241e20");
  // Layered leather strap, brass clasp and pack edge give the adventurer a clearer silhouette.
  rect(x+9,y+13+bob,3,10,"#bd9560");rect(x+11,y+17+bob,10,2,"#bd9560");
  rect(x+15,y+17+bob,3,3,"#e1c47a");rect(x+22,y+14+bob,4,7,"#5a4032");
  rect(x+22,y+15+bob,3,4,"#9a6843");
  rect(x+22,y+15,5,5,"#c47b42");rect(x+23,y+12,4,5,"#f4c56e");
  rect(x+24,y+11,2,3,"#fff0b3");
  if(Math.sin(time/130)>0.5)rect(x+26,y+10,2,2,"#fff8d6");
}
function drawMandrake(time){
  if(!state.monster.alive)return;
  const x=state.monster.x*tile,y=state.monster.y*tile;
  const pulse=Math.sin(time/270)*.8;
  rect(x+6,y+24,21,5,"#100e0b99");
  rect(x+12,y+13+pulse,10,15,"#4f7139");rect(x+8,y+16+pulse,17,7,"#6e9148");
  rect(x+10,y+8+pulse,14,11,"#a95b42");rect(x+12,y+5+pulse,11,8,"#d18454");
  rect(x+14,y+9+pulse,2,2,"#2a201c");rect(x+21,y+9+pulse,2,2,"#2a201c");
  rect(x+5,y+16+pulse,8,3,"#78984a");rect(x+1,y+18+pulse,7,2,"#587b3e");
  rect(x+21,y+17+pulse,7,3,"#78984a");rect(x+26,y+20+pulse,5,2,"#587b3e");
  rect(x+13,y+24,3,6,"#72543b");rect(x+20,y+24,3,6,"#72543b");
  rect(x+15,y+3+pulse,5,3,"#e2b06b");rect(x+17,y+1+pulse,2,3,"#f4d28b");
  // Spores drift above the mandrake; a combat tell is visible without changing its rules.
  for(let i=0;i<4;i++){
    const drift=(time/95+i*11)%24;
    const sx=x+7+i*6+Math.sin(time/330+i)*2;
    rect(sx,y+2-drift,2,2,i%2?"#c5d68b99":"#e3c47b88");
  }
  if(state.mode==="combat"&&Math.floor(time/220)%2===0)rect(x+8,y+3+pulse,17,2,"#db9870");
}
function drawLighting(time){
  rect(0,0,width,height,"rgba(10,7,5,.28)");
  ctx.save();ctx.globalCompositeOperation="lighter";
  const lights=[
    {x:state.player.x*tile+25,y:state.player.y*tile+17,r:185,color:"rgba(255,170,83,.27)"},
    ...state.decorations.filter(d=>d.kind==="torch").map(d=>({x:d.x*tile+16,y:d.y*tile+12,r:125,color:"rgba(255,153,62,.22)"})),
    ...state.decorations.filter(d=>d.kind==="crystal").map(d=>({x:d.x*tile+16,y:d.y*tile+16,r:105,color:"rgba(70,224,190,.22)"})),
  ];
  for(const source of lights){
    const g=ctx.createRadialGradient(source.x,source.y,2,source.x,source.y,source.r);
    g.addColorStop(0,source.color);g.addColorStop(.35,source.color.replace(/\.\d+\)$/, ".08)"));g.addColorStop(1,"rgba(0,0,0,0)");
    ctx.fillStyle=g;ctx.fillRect(source.x-source.r,source.y-source.r,source.r*2,source.r*2);
  }
  ctx.restore();
  const vignette=ctx.createRadialGradient(width/2,height/2,100,width/2,height/2,460);
  vignette.addColorStop(0,"#00000000");vignette.addColorStop(1,"#070807b8");
  ctx.fillStyle=vignette;ctx.fillRect(0,0,width,height);
  for(let i=0;i<18;i++){
    const seed=(i*7919+state.seed)>>>0;
    const px=(seed%width),py=((seed>>>8)%height);
    const drift=(time/90+i*17)%16;
    rect(px+(i%3)-1,py+drift,2,2,i%4===0?"#f1c97b99":"#9fd5a477");
  }
}
function draw(time){
  rect(0,0,width,height,"#202a27");
  for(let y=0;y<MAP_HEIGHT;y++)for(let x=0;x<MAP_WIDTH;x++){
    const kind=tileAt(x,y);
    if(kind==="#")drawWall(x,y);else if(kind==="~")drawWater(x,y,time);else drawFloor(x,y);
  }
  drawExit();
  state.decorations.forEach(d=>drawDecoration(d,time));
  state.resources.forEach(r=>drawResource(r,time));
  drawMandrake(time);drawPlayer(time);drawLighting(time);
  if(state.mode==="combat"){
    rect(8,8,150,24,"#111917dd");
    text("TACTICAL ENCOUNTER",16,24,"#e6bd8b","bold 10px system-ui");
  }
}

let activeCodexTab = "character";
function updateCodex(){
  const content=document.querySelector("#codex-content");
  if(!content)return;
  document.querySelectorAll("[data-codex-tab]").forEach(button=>{
    const active=button.dataset.codexTab===activeCodexTab;
    button.classList.toggle("active",active);
    button.setAttribute("aria-selected",String(active));
  });
  content.replaceChildren();
  const heading=document.createElement("h3");heading.className="codex-heading";
  const rows=[];
  let note="";
  if(activeCodexTab==="character"){
    heading.textContent="Character record";
    rows.push(["Rank",String(state.player.rank||"Unassigned")],["Level","Not assigned"],["Health",`${state.player.hp} / ${state.player.maxHp}`],["Mana",`${state.player.mana} / ${state.player.maxMana}`],["Movement",String(state.player.speed)],["Essence slots",`${state.player.essences} / 4 occupied`]);
    note="No level, attributes, or experience total has been established. This prototype does not award hidden progression.";
  }else if(activeCodexTab==="bestiary"){
    heading.textContent="Carnivorous Mandrake";
    rows.push(["Condition",state.monster.alive?"Alive · hostile":"Defeated"],["Health",`${state.monster.hp} / ${state.monster.maxHp}`],["Movement speed",String(state.monster.speed)],["Sight range",`${state.monster.sightRange} tiles`],["Hearing range",`${state.monster.hearingRange} tiles`],["Hearing threshold",String(state.monster.hearingThreshold)]);
    note="Observed prototype specimen. These values come from the current encounter state; hostile statistics do not scale with your character.";
  }else{
    heading.textContent="Expedition field notes";
    const recovered=state.resources.filter(item=>item.collected).length;
    const distance=Math.abs(state.exit.x-state.player.x)+Math.abs(state.exit.y-state.player.y);
    rows.push(["Current position",`(${state.player.x}, ${state.player.y})`],["World cycle",String(state.tick)],["Materials recovered",`${recovered} / ${state.resources.length} nodes`],["Exit distance",`${distance} tiles`],["Lantern",state.player.lantern>0?"Lit":"Out"],["Hostile specimen",state.monster.alive?"Unresolved":"Defeated"]);
    note="Local survey observations only. The field record updates as you move, collect materials, and resolve the encounter.";
  }
  content.append(heading);
  rows.forEach(([label,value])=>{
    const row=document.createElement("div");row.className="codex-entry";
    const name=document.createElement("span");name.textContent=label;
    const data=document.createElement("strong");data.textContent=value;
    row.append(name,data);content.append(row);
  });
  const foot=document.createElement("p");foot.className="codex-note";foot.textContent=note;content.append(foot);
}
\nfunction updatePanels(){
  const rankLabel=String(state.player.rank||"Normal");
  document.querySelector("#rank").textContent=rankLabel.toUpperCase();
  document.querySelector("#character-subtitle").textContent=`Unregistered · Rank ${rankLabel}`;
  document.querySelector("#speed-value").textContent=String(state.player.speed);
  document.querySelector("#lantern-value").textContent=state.player.lantern>0?"Lit":"Out";
  const recovered=state.resources.filter(item=>item.collected).length;
  document.querySelector("#quest-materials").textContent=`${recovered} / ${state.resources.length}`;
  document.querySelector("#quest-materials-bar").style.width=`${recovered/state.resources.length*100}%`;
  document.querySelector("#quest-threat").textContent=state.monster.alive?"Active":"Defeated";
  const exitDistance=Math.abs(state.exit.x-state.player.x)+Math.abs(state.exit.y-state.player.y);
  document.querySelector("#quest-exit").textContent=`${exitDistance} tiles`;
  document.querySelectorAll(".essence-socket span").forEach((node,index)=>{
    const occupied=index<state.player.essences;
    node.textContent=occupied?"Occupied":"Empty";
    node.parentElement.classList.toggle("occupied",occupied);
  });
  document.querySelector("#mode-label").textContent=state.mode==="combat"?"TACTICAL COMBAT":"REAL-TIME";
  document.querySelector("#mode-label").classList.toggle("combat",state.mode==="combat");
  document.querySelector("#health-text").textContent=`${state.player.hp} / ${state.player.maxHp}`;
  document.querySelector("#health-bar").style.width=`${state.player.hp/state.player.maxHp*100}%`;
  document.querySelector("#mana-text").textContent=`${state.player.mana} / ${state.player.maxMana}`;
  document.querySelector("#mana-bar").style.width=`${state.player.mana/state.player.maxMana*100}%`;
  document.querySelector("#essences").textContent=`${state.player.essences} / 4`;
  document.querySelector("#tick").textContent=String(state.tick);
  document.querySelector("#glowstone").textContent=state.player.inventory.glowstone;
  document.querySelector("#fungus").textContent=state.player.inventory.fungalFibre;
  document.querySelector("#core").textContent=state.player.inventory.lesserMonsterCore;
  document.querySelector("#coins").textContent=state.player.inventory.lesserSpiritCoin;
  const inventory=Object.values(state.player.inventory).reduce((a,b)=>a+b,0);
  document.querySelector("#inventory-count").textContent=`${inventory} items`;
  const combatCard=document.querySelector("#combat-card");
  combatCard.classList.toggle("hidden",state.mode!=="combat");
  document.querySelector("#enemy-health").textContent=`${state.monster.hp} / ${state.monster.maxHp}`;
  document.querySelector("#enemy-bar").style.width=`${state.monster.hp/state.monster.maxHp*100}%`;
  if(state.combat){
    const actor=state.combat.order[state.combat.turnIndex];
    document.querySelector("#turn-text").textContent=actor==="player"?`Your turn · Round ${state.combat.round}`:`Mandrake's turn · Round ${state.combat.round}`;
  }
  const playerTurn=state.combat?.order[state.combat.turnIndex]==="player";
  document.querySelectorAll("[data-combat]").forEach(button=>button.disabled=!playerTurn);
  const cinder=document.querySelector('[data-combat="cinder"]');
  cinder.disabled=!playerTurn||state.player.mana<3||state.player.cooldowns.cinderPulse>0;
  document.querySelector("#cinder-cost").textContent=state.player.cooldowns.cinderPulse>0?`cooldown ${state.player.cooldowns.cinderPulse}`:"3 mana";
  const messages=document.querySelector("#scofox-messages");
  messages.replaceChildren();
  state.scofox.messages.slice(-6).forEach(item=>{
    const bubble=document.createElement("div");bubble.className="speech"+(item.from==="You"?" player":"");
    const who=document.createElement("b");who.textContent=item.from;
    const body=document.createElement("span");body.textContent=item.text;
    bubble.append(who,body);messages.append(bubble);
  });
  messages.scrollTop=messages.scrollHeight;
  const eventLog=document.querySelector("#event-log");eventLog.replaceChildren();
  (state.log.length?state.log:[{text:"The survey begins."}]).forEach(item=>{
    const li=document.createElement("li");li.textContent=item.text;eventLog.append(li);
  });
  const signature=[state.mode,state.player.hp,state.player.mana,state.monster.hp,state.tick,state.log.length,state.scofox.messages.length].join("|");
  lastUiSignature=signature;\n  updateCodex();
}
function refresh(){updatePanels();draw(performance.now());}

function move(dx,dy){
  if(state.mode==="combat"){
    const direction=dx===1?"move-right":dx===-1?"move-left":dy===1?"move-down":"move-up";
    playerCombatAction(state,direction);refresh();return;
  }
  const result=movePlayer(state,dx,dy);
  refresh();
}
function collect(){const result=collectNearbyResource(state);if(!result.ok)state.log.unshift({tick:state.tick,text:"No resource within reach."});refresh();}
function attack(){
  if(state.mode==="combat"){playerCombatAction(state,"strike");}
  else {
    const result=playerAttackFromExploration(state);
    if(!result.ok)state.log.unshift({tick:state.tick,text:"Move adjacent to the mandrake before striking."});
  }
  refresh();
}
function save(){
  try{localStorage.setItem("project-system-buried-grotto-save",serializeGame(state));toast("Progress saved in this browser.");}
  catch(error){toast("Save failed: "+error.message);}
}
function load(){
  try{
    const raw=localStorage.getItem("project-system-buried-grotto-save");
    if(!raw){toast("No local save found.");return;}
    const restored=restoreGame(raw);
    for(const key of Object.keys(state))delete state[key];
    Object.assign(state,restored);refresh();toast("Save loaded.");
  }catch(error){toast("Could not load save: "+error.message);}
}
function toast(message){
  const node=document.createElement("div");node.className="toast";node.textContent=message;
  document.body.append(node);setTimeout(()=>node.remove(),2400);
}
function reply(event){
  event.preventDefault();const input=document.querySelector("#scofox-input");
  if(!input.value.trim())return;scofoxReply(state,input.value);input.value="";refresh();
}
function act(kind){playerCombatAction(state,kind);refresh();}
function bindControls(){
  document.addEventListener("keydown",event=>{
    if(["INPUT","TEXTAREA"].includes(document.activeElement?.tagName))return;
    const key=event.key.toLowerCase();
    const dirs={arrowup:[0,-1],w:[0,-1],arrowdown:[0,1],s:[0,1],arrowleft:[-1,0],a:[-1,0],arrowright:[1,0],d:[1,0]};
    if(dirs[key]){event.preventDefault();move(...dirs[key]);}
    else if(key==="e"){event.preventDefault();collect();}
    else if(key===" "){event.preventDefault();attack();}
  });
  document.querySelectorAll("[data-dir]").forEach(button=>button.addEventListener("click",()=>{
    const dirs={up:[0,-1],down:[0,1],left:[-1,0],right:[1,0]};move(...dirs[button.dataset.dir]);
  }));
  document.querySelectorAll("[data-action]").forEach(button=>button.addEventListener("click",()=>button.dataset.action==="collect"?collect():attack()));
  document.querySelectorAll("[data-combat]").forEach(button=>button.addEventListener("click",()=>act(button.dataset.combat)));
  document.querySelector("#save").addEventListener("click",save);
  document.querySelector("#load").addEventListener("click",load);
  document.querySelector("#reset").addEventListener("click",()=>{
    if(!confirm("Restart the small Buried Grotto field test?"))return;
    const fresh=createGameState();for(const key of Object.keys(state))delete state[key];Object.assign(state,fresh);refresh();
  });
  document.querySelector("#scofox-form").addEventListener("submit",reply);\n  document.querySelectorAll("[data-codex-tab]").forEach(button=>button.addEventListener("click",()=>{activeCodexTab=button.dataset.codexTab;updateCodex();}));
}
function frame(time){draw(time);requestAnimationFrame(frame);}
bindControls();refresh();requestAnimationFrame(frame);
setInterval(()=>{if(state.mode==="explore"&&!state.gameOver){tickWorld(state);updatePanels();}},900);
