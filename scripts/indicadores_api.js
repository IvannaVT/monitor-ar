/* Series públicas separadas del radar: el período de referencia se conserva.
   Sin escritura de N1/N2, sin interpolación, sin despliegue al consultar. */
(function(root){
'use strict';
const API={
  icg:'https://api.argentinadatos.com/v1/politica/indices/confianza-gobierno',
  mandatos:'https://api.argentinadatos.com/v1/presidentes',
  fiscal:'https://apis.datos.gob.ar/series/api/series/?ids=452.3_RESULTADO_RIO_0_M_18_54,452.3_RESULTADO_ERO_0_M_20_25&start_date=2023-12&limit=100'
};
const IDS=['452.3_RESULTADO_RIO_0_M_18_54','452.3_RESULTADO_ERO_0_M_20_25'];
const monthFormat=new Intl.DateTimeFormat('es-AR',{month:'short',year:'numeric',timeZone:'UTC'});
const number=new Intl.NumberFormat('es-AR',{minimumFractionDigits:0,maximumFractionDigits:2});
const fiscalNumber=new Intl.NumberFormat('es-AR',{maximumFractionDigits:1});
const consultation=new Intl.DateTimeFormat('es-AR',{dateStyle:'short',timeStyle:'short',timeZone:'America/Argentina/Buenos_Aires'});
const state={icg:null,fiscal:null,mandatos:null,mode:'chrono',initialized:false,busy:{},charts:{},checked:{},source:{},status:{}};
const $=id=>document.getElementById(id);
const isDate=s=>typeof s==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&!isNaN(Date.parse(s))&&new Date(s+'T00:00:00Z').toISOString().slice(0,10)===s;
const isMonth=s=>isDate(s)&&s.endsWith('-01');
const finite=n=>typeof n==='number'&&Number.isFinite(n);
const period=d=>monthFormat.format(new Date(d+'T00:00:00Z'));
const monthIndex=d=>Number(d.slice(0,4))*12+Number(d.slice(5,7))-1;
const monthAt=i=>String(Math.floor(i/12)).padStart(4,'0')+'-'+String(i%12+1).padStart(2,'0')+'-01';
const currentMonth=()=>new Intl.DateTimeFormat('sv-SE',{year:'numeric',month:'2-digit',day:'2-digit',timeZone:'America/Argentina/Buenos_Aires'}).format(new Date()).slice(0,7)+'-01';

function uniqueMonths(rows,key){
  const seen=new Set();
  for(const r of rows){const d=key(r);if(!isMonth(d)||d>currentMonth()||seen.has(d))throw Error('período inválido o duplicado');seen.add(d);}
}
function parseICG(data){
  if(!Array.isArray(data)||data.length<250)throw Error('serie histórica incompleta');
  if(data.some(r=>!r||!finite(r.valor)||r.valor<0||r.valor>5))throw Error('valor ICG fuera de escala');
  uniqueMonths(data,r=>r.fecha);
  const rows=data.map(r=>({fecha:r.fecha,valor:r.valor})).sort((a,b)=>a.fecha.localeCompare(b.fecha));
  if(rows[0].fecha!=='2001-11-01')throw Error('inicio histórico inesperado');
  return rows;
}
function parseMandatos(data){
  if(!Array.isArray(data))throw Error('mandatos no disponibles');
  const found=new Map();
  for(const r of data){
    if(!r||typeof r.nombre!=='string'||!isDate(r.inicio)||!(r.fin===null||isDate(r.fin))||(r.fin&&r.fin<r.inicio))throw Error('mandato inválido');
    if(r.fin&&r.fin<'2001-11-01')continue;
    if(r.inicio>currentMonth().slice(0,7)+'-31')continue;
    const k=r.nombre+'|'+r.inicio+'|'+r.fin;
    found.set(k,{nombre:r.nombre,inicio:r.inicio,fin:r.fin});
  }
  const sorted=[...found.values()].sort((a,b)=>a.inicio.localeCompare(b.inicio));
  if(sorted.length<7||!sorted.some(r=>r.fin===null))throw Error('cobertura de mandatos insuficiente');
  // Dos tramos de Néstor Kirchner en 2003 corresponden a una gestión continua.
  // Los períodos electivos de Cristina Fernández (2007 y 2011) se mantienen separados.
  const terms=[];
  for(const r of sorted){
    const prior=terms.at(-1);
    if(prior&&prior.nombre===r.nombre&&prior.fin===r.inicio&&prior.inicio.slice(0,4)===r.inicio.slice(0,4)){prior.fin=r.fin;continue;}
    if(prior&&(!prior.fin||r.inicio<prior.fin))throw Error('mandatos superpuestos');
    terms.push({...r});
  }
  return terms;
}
function parseFiscal(payload,checkMeta=true){
  if(checkMeta){
    if(!payload||!Array.isArray(payload.meta)||payload.meta.length!==3||payload.meta[0].frequency!=='month')throw Error('metadatos fiscales no válidos');
    for(let i=0;i<IDS.length;i++){
      const f=payload.meta[i+1]?.field;
      if(f?.id!==IDS[i]||f.units!=='Millones de pesos')throw Error('identificador o unidad fiscal inesperados');
    }
  }
  const rows=checkMeta?payload.data:payload;
  if(!Array.isArray(rows)||rows.length<12||rows.some(r=>!Array.isArray(r)||r.length!==3||r.slice(1).some(v=>v!==null&&!finite(v))))throw Error('serie fiscal incompleta');
  uniqueMonths(rows,r=>r[0]);
  const out=rows.filter(r=>r[0]>='2023-12-01').map(r=>[...r]).sort((a,b)=>a[0].localeCompare(b[0]));
  if(out.length<12||out[0][0]!=='2023-12-01'||!out.some(r=>r[1]!==null&&r[2]!==null))throw Error('cobertura fiscal insuficiente');
  return out;
}
// El período fiscal acreditado exige ambos resultados informados, no una fila vacía.
function periodoFiscal(rows){
  const completas=(rows||[]).filter(r=>isMonth(r[0])&&finite(r[1])&&finite(r[2]));
  return completas.reduce((ultimo,r)=>!ultimo||r[0]>ultimo?r[0]:ultimo,null);
}
// Meses ya difundidos por Economía que la serie de datos.gob.ar todavía no incorpora.
// La serie manda: cada comunicado se agrega solo si es posterior a su último período.
function conComunicados(series,comunicados){
  const ultimo=series.at(-1)[0];
  return series.concat((comunicados||[]).filter(c=>isMonth(c.periodo)&&c.periodo>ultimo&&finite(c.primario)&&finite(c.financiero)).map(c=>[c.periodo,c.primario,c.financiero]).sort((a,b)=>a[0].localeCompare(b[0])));
}
function avisarPeriodoFiscal(){
  if(typeof root.dispatchEvent==='function'&&typeof root.CustomEvent==='function')root.dispatchEvent(new root.CustomEvent('monitor-ar:fiscal-periodo'));
}
function monthly(rows,dateFn){
  const by=new Map(rows.map(r=>[dateFn(r),r]));const lo=monthIndex(dateFn(rows[0])),hi=monthIndex(dateFn(rows.at(-1)));
  return Array.from({length:hi-lo+1},(_,i)=>{const date=monthAt(lo+i);return {date,row:by.get(date)||null};});
}
function fullMandate(month,terms){
  const next=monthAt(monthIndex(month)+1);
  return terms.find(t=>t.inicio<=month&&(!t.fin||t.fin>=next))||null;
}
function monthOfMandate(month,t){
  // Primer mes calendario completo posterior a una asunción que no cae el día 1.
  const start=monthIndex(t.inicio)+(t.inicio.endsWith('-01')?0:1);
  return monthIndex(month)-start+1;
}
function termLabel(t){return t.nombre.replace('Cristina Fernández de Kirchner','Cristina Fernández').replace('Fernando de la Rúa','De la Rúa').replace('Eduardo Duhalde','Duhalde').replace('Néstor Kirchner','Néstor Kirchner').replace('Mauricio Macri','Macri').replace('Alberto Fernández','Alberto Fernández').replace('Javier Milei','Milei')+' · '+t.inicio.slice(0,4)+(t.fin?'–'+t.fin.slice(0,4):'–actual');}
function aligned(rows,terms){
  const buckets=terms.map(t=>({term:t,values:[]}));
  for(const r of rows){const t=fullMandate(r.fecha,terms);if(!t)continue;const b=buckets.find(x=>x.term===t);b.values.push({month:monthOfMandate(r.fecha,t),value:r.valor,date:r.fecha});}
  return buckets.filter(b=>b.values.length>=3);
}
async function get(url){
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),11000);
  try{const res=await fetch(url,{cache:'no-store',signal:controller.signal});if(!res.ok)throw Error('HTTP '+res.status);return await res.json();}
  finally{clearTimeout(timer);}
}
const storageKey='mar-indicadores-api-v1';
function save(){
  try{localStorage.setItem(storageKey,JSON.stringify({icg:state.icg,fiscal:state.fiscal,mandatos:state.mandatos,checked:state.checked}));}catch(_){}
}
function fits(oldRows,newRows,dateFn){
  if(!oldRows)return true;
  return newRows.length>=oldRows.length && dateFn(newRows.at(-1))>=dateFn(oldRows.at(-1)) && dateFn(newRows[0])===dateFn(oldRows[0]);
}
function showStatus(k,message){
  state.status[k]=message;
  const e=$(k==='icg'?'icgApiStatus':'fiscalApiStatus');if(e)e.textContent=message;
}
function updateStatus(k,extra=''){
  const d=state[k];if(!d){showStatus(k,'Datos no disponibles. '+extra);return;}
  const last=k==='icg'?d.at(-1).fecha:periodoFiscal(d);if(!last){showStatus(k,'Datos no disponibles. '+extra);return;}
  const c=state.checked[k];
  showStatus(k,'Último dato: '+period(last)+' · '+(c?(c.length===10?'Corte de respaldo al '+c.split('-').reverse().join('/'):'Corte al '+consultation.format(new Date(c))+' ART'):'Corte de respaldo')+(extra?' · '+extra:''));
}
function localColors(){
  const s=getComputedStyle(document.documentElement);
  const c=n=>s.getPropertyValue(n).trim();
  return {text:c('--fg'),dim:c('--fg-dim'),grid:c('--border'),accent:c('--accent'),palette:['--c1','--c2','--c3','--c4','--c5','--c6','--c7','--c8','--c9'].map(c)};
}
function draw(k){
  const id=k==='icg'?'icgHistoricCanvas':'fiscalApiCanvas';
  const el=$(id);if(!el||!state[k]||typeof root.Chart!=='function'||!el.closest('.panel.active'))return;
  if(state.charts[k])state.charts[k].destroy();
  const colors=localColors();
  const ticks={font:{family:'IBM Plex Mono, monospace',size:10},color:colors.dim,maxTicksLimit:12};
  const base={responsive:true,maintainAspectRatio:false,animation:false,interaction:{mode:'index',intersect:false},
    plugins:{legend:{labels:{color:colors.text,boxWidth:12,boxHeight:8,font:{size:11},usePointStyle:false}}},
    scales:{x:{ticks,grid:{display:false}},y:{ticks:{color:colors.dim,font:{size:10}},grid:{color:colors.grid}}}};
  let config;
  if(k==='fiscal'){
    const m=monthly(state.fiscal,r=>r[0]);
    config={type:'bar',data:{labels:m.map(x=>period(x.date)),datasets:[
      {label:'Resultado primario',data:m.map(x=>x.row?.[1]??null),backgroundColor:colors.palette[0],borderRadius:2},
      {label:'Resultado financiero',data:m.map(x=>x.row?.[2]??null),backgroundColor:colors.palette[2],borderRadius:2}]},
      options:base};
    base.scales.y.ticks.callback=v=>number.format(v/1e6);
    base.scales.y.title={display:true,text:'Billones de $ corrientes',color:colors.dim};
    base.scales.y.grid.color=ctx=>ctx.tick.value===0?colors.dim:colors.grid;
    base.plugins.tooltip={callbacks:{label:c=>c.dataset.label+': '+fiscalNumber.format(c.parsed.y)+' millones de $'}};
  }else if(state.mode==='aligned'&&state.mandatos){
    const b=aligned(state.icg,state.mandatos);
    const count=Math.max(1,...b.flatMap(x=>x.values.map(v=>v.month)));
    config={type:'line',data:{labels:Array.from({length:count},(_,i)=>String(i+1)),datasets:b.map((x,i)=>{
      const by=new Map(x.values.map(v=>[v.month,v.value]));
      return {label:termLabel(x.term),data:Array.from({length:count},(_,j)=>by.get(j+1)??null),borderColor:colors.palette[i%colors.palette.length],backgroundColor:colors.palette[i%colors.palette.length],borderWidth:2,pointRadius:0,pointHoverRadius:4,spanGaps:false,tension:0};
    })},options:base};
    base.scales.x.title={display:true,text:'Mes calendario completo del mandato',color:colors.dim};
    base.plugins.tooltip={callbacks:{label:c=>c.dataset.label+': '+number.format(c.parsed.y)}};
  }else{
    const m=monthly(state.icg,r=>r.fecha);
    const terms=state.mandatos||[];
    const groups=terms.map((t,i)=>({t,color:colors.palette[i%colors.palette.length]}));
    const bands={id:'icgMandateBands',beforeDatasetsDraw(chart){
      if(!groups.length)return;
      const {ctx,chartArea:a,scales:{x}}=chart;
      if(!a)return;
      ctx.save();ctx.globalAlpha=.10;
      for(const g of groups){
        const indices=m.map((x,i)=>fullMandate(x.date,terms)===g.t?i:-1).filter(i=>i>=0);
        if(!indices.length)continue;
        const left=Math.max(a.left,x.getPixelForValue(indices[0])-(x.getPixelForValue(1)-x.getPixelForValue(0))/2);
        const right=Math.min(a.right,x.getPixelForValue(indices.at(-1))+(x.getPixelForValue(1)-x.getPixelForValue(0))/2);
        ctx.fillStyle=g.color;ctx.fillRect(left,a.top,right-left,a.bottom-a.top);
      }ctx.restore();
    }};
    config={type:'line',plugins:[bands],data:{labels:m.map(x=>period(x.date)),datasets:[{label:'ICG UTDT',data:m.map(x=>x.row?.valor??null),borderColor:colors.accent,backgroundColor:colors.accent,borderWidth:2,pointRadius:0,pointHoverRadius:4,spanGaps:false,tension:0}]},options:base};
    base.plugins.legend.display=false;
    base.plugins.tooltip={callbacks:{label:c=>'ICG: '+number.format(c.parsed.y),afterLabel:c=>{const t=fullMandate(m[c.dataIndex].date,terms);return t?termLabel(t):'Mes de transición o sin asignación';}}};
  }
  if(k==='icg'){
    base.scales.y.min=0;base.scales.y.max=5;
    const legend=$('icgMandateLegend');legend.replaceChildren();
    if(state.mode==='chrono'&&state.mandatos){
      state.mandatos.forEach((t,i)=>{
        if(!state.icg.some(r=>fullMandate(r.fecha,state.mandatos)===t))return;
        const item=document.createElement('span'),dot=document.createElement('i');dot.style.background=colors.palette[i%colors.palette.length];item.append(dot,document.createTextNode(termLabel(t)));legend.append(item);
      });
    }
  }
  state.charts[k]=new root.Chart(el,config);
}
function redraw(){draw('fiscal');draw('icg');}
async function refresh(k){
  if(state.busy[k])return;
  state.busy[k]=true;const b=$(k==='icg'?'icgApiRefresh':'fiscalApiRefresh');b.disabled=true;b.setAttribute('aria-busy','true');
  showStatus(k,'Actualizando datos…'+(state[k]?' se conserva el último corte validado.':''));
  try{
    if(k==='icg'){
      const [i,m]=await Promise.all([get(API.icg),get(API.mandatos)]);
      const series=parseICG(i),terms=parseMandatos(m);
      if(!fits(state.icg,series,x=>x.fecha))throw Error('respuesta más corta o anterior al corte guardado');
      state.icg=series;state.mandatos=terms;
    }else{
      const series=conComunicados(parseFiscal(await get(API.fiscal)),state.comunicados);
      if(!fits(state.fiscal,series,x=>x[0]))throw Error('respuesta más corta o anterior al corte guardado');
      state.fiscal=series;
    }
    state.checked[k]=new Date().toISOString();
    save();updateStatus(k);if(k==='fiscal')avisarPeriodoFiscal();
  }catch(e){updateStatus(k,'No se pudo actualizar ('+(e.name==='AbortError'?'tiempo de espera':e.message)+')');}
  finally{b.disabled=false;b.removeAttribute('aria-busy');state.busy[k]=false;draw(k);}
}
function useSaved(data,stored=false){
  if(!data)return;
  try{
    const series=parseICG(data.icg),terms=parseMandatos(data.mandatos);
    if(fits(state.icg,series,x=>x.fecha)){state.icg=series;state.mandatos=terms;state.checked.icg=stored?data.checked?.icg:data.consultas?.icg||data.consulta;}
  }catch(_){}
  try{
    if(data.fiscal_comunicados)state.comunicados=data.fiscal_comunicados;
    const series=conComunicados(parseFiscal(data.fiscal,false),state.comunicados);
    if(fits(state.fiscal,series,x=>x[0])){state.fiscal=series;state.checked.fiscal=stored?data.checked?.fiscal:data.consultas?.fiscal||data.consulta;}
  }catch(_){}
}
async function init(){
  if(state.initialized){redraw();return;}state.initialized=true;
  $('icgApiRefresh').onclick=()=>refresh('icg');$('fiscalApiRefresh').onclick=()=>refresh('fiscal');
  document.querySelectorAll('#icgApiModes [data-icg-mode]').forEach(btn=>btn.onclick=()=>{
    state.mode=btn.dataset.icgMode;
    document.querySelectorAll('#icgApiModes [data-icg-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));
    draw('icg');
  });
  try{useSaved(await get('./data/indicadores_api.json'));}catch(_){}
  try{useSaved(JSON.parse(localStorage.getItem(storageKey)||'null'),true);}catch(_){}
  updateStatus('icg');updateStatus('fiscal');avisarPeriodoFiscal();redraw();
  await Promise.all([refresh('icg'),refresh('fiscal')]);
}
const api={API,IDS,parseICG,parseMandatos,parseFiscal,conComunicados,periodoFiscal:()=>periodoFiscal(state.fiscal),ultimoFiscalCompleto:periodoFiscal,monthly,fullMandate,monthOfMandate,aligned,fits,init,redraw};
if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.IndicadoresAPI=api;
})(typeof window!=='undefined'?window:globalThis);
