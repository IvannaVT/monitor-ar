/* Población por jurisdicción (Censo 2022, INDEC) consultada en ArgentinaDatos.
   Peso = población de la jurisdicción / total del país. No es padrón electoral. */
(function(root){
'use strict';
const URL_API='https://api.argentinadatos.com/v1/censo/2022/poblacion';
const RESPALDO='./data/poblacion_censo2022.json';
// Código INDEC → nombre usado en data/jurisdiccion_canon.json.
const NOMBRES={'02':'CABA','06':'Buenos Aires','10':'Catamarca','14':'Córdoba','18':'Corrientes','22':'Chaco','26':'Chubut','30':'Entre Ríos','34':'Formosa','38':'Jujuy','42':'La Pampa','46':'La Rioja','50':'Mendoza','54':'Misiones','58':'Neuquén','62':'Río Negro','66':'Salta','70':'San Juan','74':'San Luis','78':'Santa Cruz','82':'Santa Fe','86':'Santiago del Estero','90':'Tucumán','94':'Tierra del Fuego'};
const entero=new Intl.NumberFormat('es-AR');
const pct=new Intl.NumberFormat('es-AR',{minimumFractionDigits:1,maximumFractionDigits:1});
const state={filas:null,total:0,elegida:'',carga:null};

function parsePoblacion(data){
  const total=data?.pais?.poblacion,filas=data?.provincias;
  if(!Array.isArray(filas)||filas.length!==24)throw Error('cobertura de jurisdicciones incompleta');
  const ids=new Set();
  for(const r of filas){
    if(!r||!Object.hasOwn(NOMBRES,r.id)||ids.has(r.id))throw Error('jurisdicción desconocida o repetida');
    if(!Number.isInteger(r.poblacion)||r.poblacion<=0)throw Error('población inválida');
    ids.add(r.id);
  }
  if(filas.reduce((a,r)=>a+r.poblacion,0)!==total)throw Error('la suma no coincide con el total del país');
  return {total,filas:filas.map(r=>({id:r.id,nombre:NOMBRES[r.id],poblacion:r.poblacion,peso:r.poblacion/total*100})).sort((a,b)=>b.poblacion-a.poblacion)};
}
function html(d,elegida){
  const max=d.filas[0].peso;
  return '<ol class="pob-lista">'+d.filas.map(r=>{
    const activa=r.nombre===elegida;
    return '<li class="pob-fila'+(activa?' activa':'')+'" data-jurisdiccion="'+r.nombre+'"'+(activa?' aria-current="true"':'')+'><span class="pob-nombre">'+r.nombre+'</span><span class="pob-pista" aria-hidden="true"><span style="width:'+(r.peso/max*100).toFixed(2)+'%"></span></span><span class="pob-num">'+entero.format(r.poblacion)+'</span><span class="pob-peso">'+pct.format(r.peso)+'%</span></li>';
  }).join('')+'</ol>';
}
function render(){
  const box=document.getElementById('poblacionLista');
  if(!box||!state.filas)return;
  box.innerHTML=html(state,state.elegida);
  document.getElementById('poblacionEstado').textContent='Total del país: '+entero.format(state.total)+' habitantes · Censo 2022';
}
async function get(url){
  const c=new AbortController(),t=setTimeout(()=>c.abort(),11000);
  try{const r=await fetch(url,{signal:c.signal});if(!r.ok)throw Error('HTTP '+r.status);return parsePoblacion(await r.json());}
  finally{clearTimeout(t);}
}
function init(){
  if(state.carga)return state.carga;
  // El respaldo se muestra enseguida; la API lo reemplaza solo si pasa los controles.
  state.carga=(async()=>{
    let vigente=false;
    const usar=d=>{Object.assign(state,d);render();};
    const respaldo=get(RESPALDO).then(d=>{if(!vigente)usar(d);}).catch(()=>{});
    await Promise.all([respaldo,get(URL_API).then(d=>{vigente=true;usar(d);}).catch(()=>{})]);
    if(!state.filas){document.getElementById('poblacionEstado').textContent='No se pudo cargar la población. Volvé a abrir Territorio para reintentar.';state.carga=null;}
  })();
  return state.carga;
}
function elegir(nombre){state.elegida=nombre;render();}
const api={URL_API,NOMBRES,parsePoblacion,html,init,elegir};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.PoblacionAPI=api;
})(typeof window!=='undefined'?window:globalThis);
