"use strict";
const $ = id => document.getElementById(id);
const KEY = "parksim.web.v1";
const page = document.body.dataset.page;
const empty = () => ({parked:[],temporary:[],waiting:[],history:{},events:[],capacity:5,counter:101});
let state = empty(), py, ready=false, busy=false, selection="", hitboxes=[], messageTimer;
const colors=["#c5cbd0","#b94c42","#407ab5","#d1a44c","#668b70","#e5e7eb","#52525b","#8b6aae","#c47b45","#497f83"];
const formatMoney = amount => "Rs. " + Number(amount).toFixed(2);
const date = seconds => new Date(seconds*1000).toLocaleString();
const text = (id,value) => { if($(id)) $(id).textContent=value; };
const make = (tag,content,cls) => {const e=document.createElement(tag);if(content!==undefined)e.textContent=content;if(cls)e.className=cls;return e;};
function notify(message,ok=true){const el=$("message");el.textContent=message;el.className="show"+(ok?"":" error");clearTimeout(messageTimer);messageTimer=setTimeout(()=>el.className="",6500);}
function setStatus(label,kind=""){const el=$("engine-status");el.className="engine-status "+kind;el.replaceChildren(make("i"),document.createTextNode(label));}
function controls(){document.querySelectorAll("[data-action],#plate,#speed,#export-history").forEach(el=>el.disabled=!ready||busy);}
function save(){try{localStorage.setItem(KEY,JSON.stringify(state));}catch(e){notify("Browser storage is unavailable. This session cannot be saved.",false);}}
function visits(){return Object.entries(state.history).flatMap(([plate,records])=>records.map(r=>({...r,plate}))).sort((a,b)=>b.arrival-a.arrival);}
function stats(){
  let occupied=state.parked.length+state.temporary.length,free=state.capacity-occupied,percent=Math.round(occupied/state.capacity*100);
  text("capacity",state.capacity);text("parked",state.parked.length);text("temporary",state.temporary.length);text("waiting",state.waiting.length);text("available",free);
  text("occupancy-text",occupied+" / "+state.capacity);text("occ-percent",percent+"%");
  if($("occupancy-bar")){$("occupancy-bar").style.width=percent+"%";$("occupancy-bar").style.background=free===0?"#facc15":"#86efac";}
  text("gate-status",state.temporary.length?"Relocation active":free===0?"Parking full":"Gate ready");
  if($("gate-status"))$("gate-status").style.color=state.temporary.length||!free?"#facc15":"#86efac";
  if($("occupancy-circle"))$("occupancy-circle").style.borderColor=percent===100?"#facc15":"#334246";
  if($("dashboard-state"))$("dashboard-state").replaceChildren(make("p",occupied+" occupied · "+free+" available · "+state.waiting.length+" waiting"));
}
function activity(){
  const el=$("activity-log");if(!el)return;el.replaceChildren();
  if(!state.events.length){el.append(make("p","No operations yet. Use the simulator to begin."));return;}
  state.events.slice(-5).reverse().forEach(entry=>{const row=make("div",undefined,"log-row");row.append(make("time",new Date(entry.time*1000).toLocaleTimeString([], {hour:"2-digit",minute:"2-digit",second:"2-digit"})),make("span",entry.message));el.append(row);});
}
function renderSummary(){
  const target=$("visit-summary");if(!target)return;const all=visits(), closed=all.filter(v=>v.departure!==null);
  target.replaceChildren();
  [["Total visits",all.length],["Active visits",all.length-closed.length],["Fees collected",formatMoney(closed.reduce((a,b)=>a+b.fee,0))]].forEach(([label,val])=>{const row=make("div",undefined,"metric-row");row.append(make("span",label),make("strong",String(val)));target.append(row);});
}
function renderLocations(){const el=$("location-list");if(!el)return;el.replaceChildren();[["Main stack",state.parked],["Temporary stack",state.temporary],["Waiting queue",state.waiting]].forEach(([label,arr])=>{let row=make("div",undefined,"location-row");row.append(make("strong",label),make("span",arr.join(", ")||"Empty"));el.append(row);});}
function duration(v){if(v.departure===null)return "—";let min=Math.floor((v.departure-v.arrival)/60);return Math.floor(min/60)+"h "+min%60+"m";}
function renderHistory(){
  const el=$("history-body");if(!el)return;const q=$("history-search").value.trim().toUpperCase(),rows=visits().filter(v=>v.plate.includes(q));el.replaceChildren();
  if(!rows.length){const tr=make("tr"),td=make("td",q?"No matching visits.":"No parking visits yet. Park a vehicle in the simulator.");td.colSpan=6;tr.append(td);el.append(tr);return;}
  rows.forEach(v=>{const tr=make("tr");[v.plate,date(v.arrival),v.departure===null?"—":date(v.departure),duration(v),v.departure===null?"—":v.fee.toFixed(2)].forEach(val=>tr.append(make("td",String(val))));let td=make("td");td.append(make("span",v.departure===null?"Active":"Departed","status-pill"+(v.departure===null?"":" closed")));tr.append(td);el.append(tr);});
}
function renderOverflow(){const el=$("queue-extra");if(!el)return;el.replaceChildren();el.hidden=state.waiting.length<=5;if(!el.hidden){el.append(make("span","Additional waiting vehicles: "));state.waiting.slice(5).forEach(v=>{let b=make("button",v,"secondary");b.onclick=()=>selectVehicle(v);el.append(b);});}}
function render(){stats();activity();renderSummary();renderLocations();renderHistory();renderOverflow();drawMap(state);}
function selectVehicle(v){if(!ready||busy)return;selection=v;if($("plate"))$("plate").value=v;drawMap(state);}
function positions(s){
  const map=new Map();[["parked",s.parked,70],["temporary",s.temporary,265],["waiting",s.waiting.slice(0,5),440]].forEach(([zone,arr,y])=>arr.forEach((v,i)=>map.set(v,{x:39+i*184+81,y:y+58,zone})));return map;
}
function drawMap(s,moving=null,gateOpen=false){
  const canvas=$("parking-map");if(!canvas)return;const c=canvas.getContext("2d"),W=1000,H=610;
  c.clearRect(0,0,W,H);c.fillStyle="#41494e";c.fillRect(0,0,W,H);
  const line=(x1,y1,x2,y2,color,width=1,dash=[])=>{c.beginPath();c.strokeStyle=color;c.lineWidth=width;c.setLineDash(dash);c.moveTo(x1,y1);c.lineTo(x2,y2);c.stroke();c.setLineDash([]);};
  const label=(v,x,y,color="#f4f6f5",size=12,bold=false,align="left")=>{c.fillStyle=color;c.font=(bold?"700 ":"500 ")+size+"px Segoe UI, Arial";c.textAlign=align;c.textBaseline="middle";c.fillText(v,x,y);};
  const rect=(x,y,w,h,fill,stroke,r=6)=>{c.beginPath();c.roundRect(x,y,w,h,r);if(fill){c.fillStyle=fill;c.fill();}if(stroke){c.strokeStyle=stroke;c.lineWidth=1.5;c.stroke();}};
  const arrow=(x1,y,x2,color)=>{line(x1,y,x2,y,color,2);line(x2,y,x2-9*Math.sign(x2-x1),y-5,color,2);line(x2,y,x2-9*Math.sign(x2-x1),y+5,color,2);};
  // Map markings follow the original desktop layout.
  rect(18,17,964,176,"#343d40","#566267",7);rect(18,215,964,171,"#343d40","#566267",7);rect(18,395,964,164,"#343d40","#566267",7);
  line(22,203,976,203,"#cbd5d7",2,[18,14]);arrow(453,203,545,"#facc15");
  const zones=[{title:"ZONE A · MAIN PARKING STACK",tag:"LIFO",arr:s.parked,top:s.parked.length-1,y:70,col:"#facc15",prefix:"P",zone:"parked"},{title:"ZONE B · TEMPORARY RELOCATION",tag:"LIFO",arr:s.temporary,top:s.temporary.length-1,y:265,col:"#86efac",prefix:"T",zone:"temporary"},{title:"ZONE C · WAITING QUEUE",tag:"FIFO",arr:s.waiting.slice(0,5),top:0,y:440,col:"#fdba74",prefix:"Q",zone:"waiting"}];
  zones.forEach(z=>{
    label(z.title,39,z.y-31,z.col,15,true);label(z.tag,956,z.y-31,z.col,12,true,"right");
    for(let i=0;i<5;i++){
      const x=39+i*184,v=z.arr[i],isTop=v&&i===z.top,selected=v&&v===selection;
      rect(x,z.y,162,104,"#293236",selected?"#fff":isTop?"#facc15":z.col+"8c",5);
      if(isTop||selected){c.strokeStyle=selected?"#fff":"#facc15";c.lineWidth=2.3;c.stroke();}
      const name=z.prefix+String(i+1).padStart(2,"0")+(isTop?(z.zone==="waiting"?" · FRONT":" · TOP"):"");
      label(name,x+10,z.y+13,isTop?"#facc15":"#b9c2c4",10,true);
      if(!v){label("FREE",x+81,z.y+57,"#717e83",13,true,"center");line(x+20,z.y+81,x+142,z.y+81,"#536166",1,[5,8]);}
    }
  });
  function car(v,x,y,alpha=1){
    const b=colors[[...v].reduce((a,b)=>a+b.charCodeAt(0),0)%colors.length];
    c.save();c.globalAlpha=alpha;c.translate(x,y-4);
    rect(-50,-21,100,49,"#111c20b0",null,12);
    [-42,29].forEach(xx=>{rect(xx,-26,16,7,"#141b1d",null,2);rect(xx,20,16,7,"#141b1d",null,2);});
    const gradient=c.createLinearGradient(0,-24,0,24);gradient.addColorStop(0,"#ffffff70");gradient.addColorStop(.3,b);gradient.addColorStop(1,b);
    rect(-48,-23,96,46,gradient,"#162127",14);
    rect(-25,-17,49,34,"#1a2a32","#b9cbd355",7);rect(-13,-17,25,34,b,null,4);
    line(-7,-18,-7,18,"#ffffff44",1);line(15,-18,15,18,"#ffffff66",1);
    rect(37,-15,6,10,"#fff6c7",null,2);rect(37,5,6,10,"#fff6c7",null,2);
    rect(-44,-15,5,10,"#d94f46",null,2);rect(-44,5,5,10,"#d94f46",null,2);
    label(v,0,39,"#f1f5f5",11,true,"center");c.restore();
  }
  hitboxes=[];
  const p=positions(s);
  for(const [v,a] of p){if(moving&&moving.has(v))continue;car(v,a.x,a.y);hitboxes.push({v,x:a.x-70,y:a.y-50,w:140,h:88});}
  if(moving)for(const [v,a] of moving)car(v,a.x,a.y,a.alpha);
  label("STACK BOTTOM",39,183,"#aeb9bd",10,true);label("GATE SIDE →",956,183,"#facc15",10,true,"right");
  label(s.temporary.length?s.temporary.length+" relocated":"Temporary stack empty",39,377,"#aeb9bd",10,true);
  label(s.waiting.length?"FRONT: "+s.waiting[0]:"No vehicles waiting",39,550,"#fdba74",10,true);
  label(s.waiting.length?"REAR: "+s.waiting.at(-1):"",956,550,"#fdba74",10,true,"right");
  rect(18,570,964,24,"#293236","#566267",5);
  label("ENTRY / EXIT GATE",37,582,"#aab8bc",11,true);label(gateOpen?"OPEN · VEHICLE MOVEMENT":s.temporary.length?"LOCKED · RELOCATION":"READY",500,582,gateOpen?"#86efac":s.temporary.length?"#facc15":"#aab8bc",11,true,"center");
  const gx=913;line(gx,575,gx,590,"#d8e0e1",4);if(gateOpen){line(gx,575,gx+19,567,"#86efac",5);}else{line(gx,575,gx+43,575,"#facc15",5);}
}
function transition(from,to,ms){
  if(!$("parking-map")||window.matchMedia("(prefers-reduced-motion: reduce)").matches){drawMap(to);return Promise.resolve();}
  const a=positions(from),b=positions(to),changes=new Map();
  for(const v of new Set([...a.keys(),...b.keys()])){
    const src=a.get(v),dest=b.get(v);
    if(src&&dest&&src.x===dest.x&&src.y===dest.y)continue;
    changes.set(v,{src:src||{x:975,y:582},dest:dest||{x:975,y:582},fadeIn:!src,fadeOut:!dest});
  }
  if(!changes.size){drawMap(to);return Promise.resolve();}
  return new Promise(resolve=>{let start=performance.now();function tick(now){let t=Math.min(1,(now-start)/ms),ease=t*t*(3-2*t),moving=new Map();for(const [v,m] of changes)moving.set(v,{x:m.src.x+(m.dest.x-m.src.x)*ease,y:m.src.y+(m.dest.y-m.src.y)*ease,alpha:m.fadeIn?Math.min(1,t*4):m.fadeOut?Math.min(1,(1-t)*4):1});drawMap(to,moving,true);if(t<1)requestAnimationFrame(tick);else{drawMap(to);resolve();}}requestAnimationFrame(tick);});
}
async function run(action){
  if(!ready||busy)return;
  if((action==="reset"||action==="demo")&&(state.parked.length||state.temporary.length||state.waiting.length||visits().length)&&!confirm(action==="demo"?"Replace current parking state and history with demo vehicles?":"Clear all current vehicles and visit history?"))return;
  busy=true;controls();text("map-state","Processing");
  let before=state;
  try{
    py.globals.set("web_action",action);py.globals.set("web_value",$("plate")?.value||"");
    const result=JSON.parse(py.runPython("dispatch(web_action, web_value)"));
    state=result.state;save();
    if(action==="find"&&result.found)selection=$("plate").value.trim().toUpperCase().replace(/\s+/g,"-");
    if(["reset","demo"].includes(action)){selection="";if($("plate"))$("plate").value="";}
    if(result.ok&&$("parking-map")){
      const speed=Number($("speed").value);
      for(const frame of result.frames){await transition(before,frame,speed);before=frame;}
    }
    render();notify(result.message,result.ok);
  }catch(e){console.error(e);notify("Operation failed: "+e.message,false);}
  finally{busy=false;controls();text("map-state","Ready");}
}
function exportCSV(){
  const rows=[["Vehicle","Arrival","Departure","Fee (PKR)"],...visits().map(v=>[v.plate,date(v.arrival),v.departure===null?"":date(v.departure),v.departure===null?"":v.fee.toFixed(2)])];
  const csv=rows.map(r=>r.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(",")).join("\r\n");
  const link=make("a");link.href=URL.createObjectURL(new Blob([csv],{type:"text/csv;charset=utf-8"}));link.download="PARKSIM-history.csv";link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);
}
async function initialize(){
  controls();render();
  if(location.protocol==="file:"){setStatus("Local server required","error");notify("Run via GitHub Pages or a local HTTP server, not by opening the HTML file directly.",false);return;}
  try{
    py=await loadPyodide({indexURL:new URL("runtime/",location.href).href});
    for(const module of ["stack.py","parking_manager.py","queue_manager.py","web_bridge.py"]){
      const response=await fetch("python/"+module);if(!response.ok)throw new Error("Cannot load "+module);
      py.FS.writeFile(module,await response.text());
    }
    py.runPython("from web_bridge import initialize, dispatch");
    let stored="";try{stored=localStorage.getItem(KEY)||"";}catch(e){}
    py.globals.set("saved_json",stored);
    try{state=JSON.parse(py.runPython("initialize(saved_json)"));}
    catch(e){console.warn(e);state=JSON.parse(py.runPython("initialize('')"));notify("Saved state is invalid. It was not overwritten; reset or load a demo to begin again.",false);}
    ready=true;setStatus("Python engine ready","ready");render();controls();
  }catch(e){console.error(e);setStatus("Python engine unavailable","error");notify("Could not initialize Python. Refresh or check that the runtime files were uploaded.",false);}
}
document.querySelectorAll("[data-action]").forEach(b=>b.addEventListener("click",()=>run(b.dataset.action)));
$("plate")?.addEventListener("input",()=>{selection="";drawMap(state);});
$("plate")?.addEventListener("keydown",e=>{if(e.key==="Enter"){e.preventDefault();run("arrive");}});
$("parking-map")?.addEventListener("click",e=>{let r=e.currentTarget.getBoundingClientRect(),x=(e.clientX-r.left)*1000/r.width,y=(e.clientY-r.top)*610/r.height;const hit=hitboxes.find(h=>x>=h.x&&x<=h.x+h.w&&y>=h.y&&y<=h.y+h.h);if(hit)selectVehicle(hit.v);});
$("history-search")?.addEventListener("input",renderHistory);$("export-history")?.addEventListener("click",exportCSV);
window.addEventListener("pageshow",e=>{if(e.persisted)location.reload();});
initialize();
