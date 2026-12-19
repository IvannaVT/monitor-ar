/* Monitor AR · Congreso 2027. Fuente independiente de N1/N2. */
(function(root){
"use strict";
const API={diputados:"https://api.argentinadatos.com/v1/diputados/diputados",senadores:"https://api.argentinadatos.com/v1/senado/senadores"};
const PROVINCES=["Buenos Aires","CABA","Catamarca","Chaco","Chubut","Córdoba","Corrientes","Entre Ríos","Formosa","Jujuy","La Pampa","La Rioja","Mendoza","Misiones","Neuquén","Río Negro","Salta","San Juan","San Luis","Santa Cruz","Santa Fe","Santiago del Estero","Tierra del Fuego","Tucumán"];
const SEN2027=new Set(["Catamarca","Chubut","Córdoba","Corrientes","La Pampa","Mendoza","Santa Fe","Tucumán"]);
const EXPECTED_DIP=[35,12,2,3,3,9,4,4,3,3,2,3,5,4,2,3,4,3,2,2,10,4,3,5];
const norm=s=>String(s||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim();
const date=s=>String(s||"").slice(0,10);
const validDate=s=>/^\d{4}-\d{2}-\d{2}$/.test(date(s));
function province(s){const n=norm(s);if(n==="ciudad de buenos aires"||n==="ciudad autonoma de buenos aires")return "CABA";if(n.startsWith("tierra del fuego"))return "Tierra del Fuego";return PROVINCES.find(x=>norm(x)===n);}
function active(r,k,t){
 const p=k==="diputados"?r.periodoMandato:r.periodoLegal;
 if(!p||!validDate(p.inicio)||!validDate(p.fin)||date(p.inicio)>t||date(p.fin)<t)return false;
 if(k==="diputados"){const b=r.periodoBloque||{};return (!r.ceseFecha||date(r.ceseFecha)>=t)&&(!b.inicio||date(b.inicio)<=t)&&(!b.fin||date(b.fin)>=t);}
 const q=r.periodoReal||{};return validDate(q.inicio)&&date(q.inicio)<=t&&(!q.fin||date(q.fin)>=t);
}
function parse(rows,k,t){
 if(!Array.isArray(rows)||!validDate(t)||t>="2027-12-10")throw Error("Corte o formato incompatible con línea de base 2027");
 const ids=new Set(),seats=new Set(),result=[];
 for(const r of rows.filter(x=>active(x,k,t))){
  const p=province(r.provincia),id=String(r.id||""),b=String(r.bloque||"").trim(),fin=date((k==="diputados"?r.periodoMandato:r.periodoLegal).fin);
  if(!p||!id||ids.has(id)||!b)throw Error("Identidad, bloque o distrito sin acreditar");
  ids.add(id);
  if(k==="diputados"&&r.banca!=null){if(seats.has(r.banca))throw Error("Banca repetida");seats.add(r.banca);}
  const renueva=k==="diputados"?fin.startsWith("2027"):SEN2027.has(p);
  const discrepancia=k==="senadores"&&renueva!==fin.startsWith("2027");
  if(discrepancia&&!(id==="576"&&p==="Tucumán"&&renueva&&fin==="2029-12-09"))throw Error("Nueva discrepancia de mandato: "+id);
  result.push({id,nombre:k==="diputados"?[r.apellido,r.nombre].filter(Boolean).join(", "):r.nombre,provincia:p,bloque:b,finApi:fin,renueva,discrepancia});
 }
 validate(result,k);
 return result;
}
function validate(rows,k){
 if(!Array.isArray(rows)||rows.length!==(k==="diputados"?257:72))throw Error("Cobertura distinta del total de bancas: requiere revisión");
 if(new Set(rows.map(x=>x.id)).size!==rows.length)throw Error("Identidad duplicada");
 for(const [i,p] of PROVINCES.entries()){
  const r=rows.filter(x=>x.provincia===p),n=r.filter(x=>x.renueva).length;
  if(k==="senadores"&&(r.length!==3||n!==(SEN2027.has(p)?3:0)))throw Error("Composición territorial Senado inconsistente");
  if(k==="diputados"&&n!==EXPECTED_DIP[i])throw Error("Renovación Diputados discrepante en "+p);
 }
}
function blocks(rows){
 const m=new Map();for(const r of rows){const o=m.get(r.bloque)||{bloque:r.bloque,total:0,renueva:0,permanece:0};o.total++;o[r.renueva?"renueva":"permanece"]++;m.set(r.bloque,o);}
 return [...m.values()].sort((a,b)=>b.total-a.total||a.bloque.localeCompare(b.bloque,"es"));
}
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const today=()=>new Intl.DateTimeFormat("sv-SE",{timeZone:"America/Argentina/Buenos_Aires",year:"numeric",month:"2-digit",day:"2-digit"}).format(new Date());
const pretty=s=>s.split("-").reverse().join("/");
const state={data:null,baseline:null,mode:"panorama",district:"Buenos Aires",map:null,loading:false,loaded:false};
function render(){
 const el=document.getElementById("elec2027Content");if(!el||!state.data)return;
 const {diputados:d,senadores:s}=state.data;
 const summary=(name,rows,quorum)=>{const n=rows.filter(x=>x.renueva).length;return '<div class="chart-wrap e27-mosaic"><h3>'+name+'</h3><div class="e27-numbers">'+[["Bancas",rows.length],["Renueva 2027",n],["Permanece",rows.length-n],["Quórum",quorum]].map(([label,num])=>'<div class="kpi"><div class="kpi-label">'+label+'</div><div class="kpi-num">'+num+'</div></div>').join("")+'</div></div>';};
 const chart=(name,rows)=>'<div class="chart-wrap"><h3>'+name+' · bancas por bloque</h3><div class="e27-key"><span>● Permanecen</span><span>▧ Renuevan en 2027</span></div><div class="e27-blocks">'+blocks(rows).map(b=>'<div class="e27-row"><div class="e27-label">'+esc(b.bloque)+'</div><div class="e27-track" title="'+b.permanece+' permanecen · '+b.renueva+' renuevan"><div class="e27-keep" style="width:'+100*b.permanece/Math.max(...blocks(rows).map(x=>x.total))+'%"></div><div class="e27-renew" style="width:'+100*b.renueva/Math.max(...blocks(rows).map(x=>x.total))+'%"></div></div><div class="e27-count">'+b.permanece+' + '+b.renueva+' = <b>'+b.total+'</b></div></div>').join("")+'</div><p class="source">Bloques según denominación de la API; sin fusionar alianzas. Escala: bloque de mayor tamaño de cada cámara.</p></div>';
 const changes=(name,rows,base)=>{if(!base)return "";const cur=new Map(blocks(rows).map(b=>[b.bloque,b.total])),prev=new Map(blocks(base).map(b=>[b.bloque,b.total]));const diff=[...new Set([...cur.keys(),...prev.keys()])].map(k=>[k,(cur.get(k)||0)-(prev.get(k)||0)]).filter(x=>x[1]);return '<div class="chart-wrap"><h3>'+name+' · cambios netos de bancas</h3><p class="source">Contra el corte base del '+pretty(state.baseline.corte)+'. No equivale a resultado electoral.</p>'+(diff.length?'<div class="table-wrap"><table><thead><tr><th>Bloque</th><th>Variación</th></tr></thead><tbody>'+diff.map(([k,n])=>'<tr><td>'+esc(k)+'</td><td>'+(n>0?"+":"")+n+'</td></tr>').join("")+'</tbody></table></div>':'<p>Sin cambios netos por bloque respecto del corte base.</p>')+'</div>';};
 const roster=(name,rows)=>'<div class="chart-wrap"><h3>'+name+' · '+esc(state.district)+'</h3><div class="table-wrap"><table><thead><tr><th>Legislador/a</th><th>Bloque</th><th>Situación 2027</th></tr></thead><tbody>'+rows.filter(x=>x.provincia===state.district).sort((a,b)=>Number(b.renueva)-Number(a.renueva)||a.nombre.localeCompare(b.nombre,"es")).map(x=>'<tr><td>'+esc(x.nombre)+'</td><td>'+esc(x.bloque)+'</td><td>'+(x.renueva?'Renueva':'Permanece')+(x.discrepancia?' †':'')+'</td></tr>').join("")+'</tbody></table></div></div>';
 const geo=(name,rows,max)=>{if(!state.map)return "";return '<div class="chart-wrap"><h3>'+name+'</h3><svg class="e27-map" viewBox="'+esc(state.map.viewBox)+'" aria-label="Mapa de renovación '+name+'">'+state.map.paths.map(p=>{const n=rows.filter(x=>x.provincia===p.provincia&&x.renueva).length;return '<path d="'+esc(p.path)+'" data-district="'+esc(p.provincia)+'" tabindex="0" role="button" aria-label="'+esc(p.provincia)+': '+n+' bancas" fill="var(--accent)" fill-opacity="'+(n?0.25+0.75*n/max:0.06)+'" stroke="'+(p.provincia===state.district?'var(--fg)':'var(--border)')+'" stroke-width="'+(p.provincia===state.district?'1.5':'0.65')+'"><title>'+esc(p.provincia)+' · '+n+' bancas</title></path>';}).join("")+'</svg><p class="source">Bancas a renovar · intensidad según cantidad.</p></div>';};
 const territory=()=>'<div class="e27-grid">'+geo("Diputados",d,35)+geo("Senado",s,3)+'</div>'+'<div class="chart-wrap"><h3>Renovación por distrito</h3><p class="source">Seleccione un distrito para consultar sus legisladores. D: Diputados · S: Senado.</p><div class="e27-territory">'+PROVINCES.map(p=>{const a=d.filter(x=>x.provincia===p&&x.renueva).length,b=s.filter(x=>x.provincia===p&&x.renueva).length;return '<button class="e27-district'+(p===state.district?' selected':'')+'" data-district="'+esc(p)+'" aria-pressed="'+(p===state.district)+'"><b>'+esc(p)+'</b><span>D '+a+' · S '+b+'</span></button>';}).join("")+'</div></div><div class="e27-grid">'+roster("Diputados",d)+roster("Senado",s)+'</div>';
 const m=state.mode;
 el.innerHTML=m==="panorama"?'<div class="e27-grid">'+summary("Diputados",d,129)+summary("Senado",s,37)+'</div><div class="e27-grid">'+chart("Diputados",d)+chart("Senado",s)+'</div><div class="e27-grid">'+changes("Diputados",d,state.baseline?.diputados)+changes("Senado",s,state.baseline?.senadores)+'</div>':m==="diputados"?summary("Diputados",d,129)+chart("Diputados",d):m==="senadores"?summary("Senado",s,37)+chart("Senado",s):territory();
 el.querySelectorAll("[data-district]").forEach(b=>{b.onclick=()=>{state.district=b.dataset.district;render();Array.from(el.querySelectorAll("button[data-district]")).find(x=>x.dataset.district===state.district)?.focus();};if(b.tagName.toLowerCase()!=="button")b.onkeydown=e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();b.onclick();}};});
}
function mode(m){state.mode=m;document.querySelectorAll("#elec2027Nav [data-mode]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.mode===m)));render();}
function note(s){const e=document.getElementById("elec2027Status");if(e)e.textContent=s;}
async function get(url){
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),12000);
 try{const r=await fetch(url,{cache:"no-store",signal:controller.signal});if(!r.ok)throw Error("HTTP "+r.status);return await r.json();}finally{clearTimeout(timer);}
}
async function refresh(){
 if(state.loading)return;state.loading=true;
 const b=document.getElementById("elec2027Refresh");if(b){b.disabled=true;b.setAttribute('aria-busy','true');}
 note(state.data?"Consultando API · se conserva el último corte validado…":"Consultando ambas cámaras…");
 try{
  const t=today(),[rd,rs]=await Promise.all([get(API.diputados),get(API.senadores)]);
  state.data={corte:t,diputados:parse(rd,"diputados",t),senadores:parse(rs,"senadores",t)};
  render();note("API consultada el "+pretty(t)+" · "+new Intl.DateTimeFormat("es-AR",{hour:"2-digit",minute:"2-digit",timeZone:"America/Argentina/Buenos_Aires"}).format(new Date())+" ART · composición al corte de consulta.");
 }catch(e){note((state.data?"Último corte validado: "+pretty(state.data.corte)+". ":"Sin datos válidos. ")+"No se pudo actualizar: "+e.message+".");}
 finally{state.loading=false;if(b){b.disabled=false;b.removeAttribute('aria-busy');}}
}
async function init(){
 if(state.loaded){render();return;}state.loaded=true;
 document.querySelectorAll("#elec2027Nav [data-mode]").forEach(b=>b.onclick=()=>mode(b.dataset.mode));
 document.getElementById("elec2027Refresh").onclick=refresh;
 try{const d=await get("./data/congreso_2027.json");validate(d.diputados,"diputados");validate(d.senadores,"senadores");state.baseline=d;state.data=d;render();note("Corte guardado: "+pretty(d.corte));}catch(e){note("No se pudo cargar el corte inicial.");}
 try{state.map=await get("./data/congreso_2027_mapa.json");render();}catch(e){console.warn("Mapa territorial no disponible",e);}
 await refresh();
}
const api={API,PROVINCES,SEN2027,parse,validate,blocks,init,refresh};
if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.Elecciones2027=api;
})(typeof window!=="undefined"?window:globalThis);
