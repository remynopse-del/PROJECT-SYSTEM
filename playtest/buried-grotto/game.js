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
  const colors=["#51463d","#574a40","#4d443d","#594b40"];
  rect(x*tile,y*tile,tile,tile,colors[variant]);
  rect(x*tile+2,y*tile+2,28,28,"#ffffff06");
  const seed=(x*73+y*131+state.seed)>>>0;
  for(let i=0;i<3;i++){
    const px=x*tile+4+((seed>>(i*4))&19), py=y*tile+5+((seed>>(i*5+3))&18);
    rect(px,py,2,2,i===0?"#75635455":"#241f1b55");
  }
  rect(x*tile,y*tile+30,tile,2,"#241f1b22");
}
function drawWall(x,y){
  rect(x*tile,y*tile,tile,tile,"#333b39");
  rect(x*tile+1,y*tile+1,30,13,"#60645c");
  rect(x*tile+2,y*tile+15,28,14,"#4c5550");
  rect(x*tile+4,y*tile+3,10,2,"#818073");
  rect(x*tile+17,y*tile+17,10,2,"#778078");
  rect(x*tile+15,y*tile+1,2,13,"#252d2b");
  rect(x*tile+1,y*tile+14,30,2,"#252d2b");
}
function drawWater(x,y,time){
  rect(x*tile,y*tile,tile,tile,"#243f43");
  rect(x*tile+3,y*tile+5,11,3,"#5b9290");
  rect(x*tile+17,y*tile+19,9,2,"#4d7777");
  rect(x*tile+((Math.floor(time/450)+x*3)%22)+3,y*tile+12,4,2,"#86b5a0");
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
    rect(x+14,y+16,4,10,"#a18b70");rect(x+10,y+13,12,5,"#a75f57");
    rect(x+12,y+11,8,3,"#d18b6e");rect(x+13,y+13,2,2,"#f0d6ad");
  }else{
    const pulse=0.65+Math.sin(time/500+item.x)*.2;
    const g=ctx.createRadialGradient(x+16,y+16,1,x+16,y+16,17);
    g.addColorStop(0,`rgba(116,187,173,${pulse*.38})`);g.addColorStop(1,"#00000000");
    ctx.fillStyle=g;ctx.fillRect(x,y,tile,tile);
    rect(x+13,y+8,6,17,"#6c9c8a");rect(x+10,y+13,12,7,"#b6d4a4");
    rect(x+14,y+11,4,10,"#e1e4b8");
  }
}
function drawExit(){
  const x=state.exit.x*tile,y=state.exit.y*tile;
  rect(x+5,y+4,22,25,"#242b29");rect(x+8,y+7,16,19,"#c39b5e");
  rect(x+11,y+10,10,16,"#1d2c2c");rect(x+14,y+16,3,3,"#dfc77d");
}
function drawPlayer(time){
  const x=state.player.x*tile,y=state.player.y*tile;
  rect(x+8,y+23,16,5,"#1a1d1b66");
  rect(x+10,y+13,12,14,"#455c63");rect(x+8,y+18,16,8,"#31484d");
  rect(x+11,y+7,10,10,"#d2a77d");rect(x+10,y+4,12,5,"#4a3730");
  rect(x+9,y+11,3,5,"#4b3831");rect(x+14,y+10,2,2,"#211f1b");
  rect(x+22,y+15,4,4,"#b4a36c");rect(x+23,y+12,3,4,"#f2d98a");
  if(Math.sin(time/160)>0.6)rect(x+24,y+10,2,2,"#fff1b5");
}
function drawMandrake(time){
  if(!state.monster.alive)return;
  const x=state.monster.x*tile,y=state.monster.y*tile;
  rect(x+8,y+23,17,5,"#171d19aa");
  rect(x+12,y+12,10,15,"#566f42");rect(x+8,y+15,17,7,"#70894d");
  rect(x+11,y+7,13,10,"#b47a60");rect(x+13,y+5,9,7,"#d09a72");
  rect(x+15,y+9,2,2,"#2b2421");rect(x+21,y+9,2,2,"#2b2421");
  rect(x+5,y+17,7,3,"#788f4d");rect(x+1,y+18,6,2,"#647e45");
  rect(x+21,y+18,7,3,"#788f4d");rect(x+26,y+20,5,2,"#647e45");
  rect(x+14,y+24,3,6,"#6d5b42");rect(x+20,y+24,3,6,"#6d5b42");
  if(state.mode==="combat"&&Math.floor(time/250)%2===0)rect(x+10,y+3,16,2,"#d18a68");
}
function drawLighting(time){
  const px=state.player.x*tile+16,py=state.player.y*tile+16;
  const radius=state.mode==="combat"?145:190;
  const light=ctx.createRadialGradient(px,py,18,px,py,radius);
  light.addColorStop(0,"rgba(5,8,10,0)");
  light.addColorStop(.55,"rgba(5,8,10,.12)");
  light.addColorStop(1,"rgba(5,8,10,.77)");
  ctx.fillStyle=light;ctx.fillRect(0,0,width,height);
  for(const d of state.decorations.filter(x=>x.kind==="crystal")){
    const cx=d.x*tile+16,cy=d.y*tile+16;
    const g=ctx.createRadialGradient(cx,cy,1,cx,cy,54);
    g.addColorStop(0,"rgba(117,190,169,.15)");g.addColorStop(1,"rgba(117,190,169,0)");
    ctx.fillStyle=g;ctx.fillRect(cx-55,cy-55,110,110);
  }
  const vignette=ctx.createRadialGradient(width/2,height/2,110,width/2,height/2,460);
  vignette.addColorStop(0,"#00000000");vignette.addColorStop(1,"#080c0d66");
  ctx.fillStyle=vignette;ctx.fillRect(0,0,width,height);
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
function updatePanels(){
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
  lastUiSignature=signature;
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
  document.querySelector("#scofox-form").addEventListener("submit",reply);
}
function frame(time){draw(time);requestAnimationFrame(frame);}
bindControls();refresh();requestAnimationFrame(frame);
setInterval(()=>{if(state.mode==="explore"&&!state.gameOver){tickWorld(state);updatePanels();}},900);
