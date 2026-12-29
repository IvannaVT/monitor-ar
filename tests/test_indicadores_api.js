'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const api=require('../scripts/indicadores_api.js');
const d=require('../data/indicadores_api.json');
const icg=api.parseICG(d.icg);
assert(icg.length>=301);
assert.equal(icg[0].fecha,'2001-11-01');
// El respaldo se renueva solo: se fija el histórico, no el último mes.
assert.equal(icg.find(r=>r.fecha==='2026-11-01').valor.toFixed(2),'2.04');
assert.throws(()=>api.parseICG([...icg,icg.at(-1)]),/duplicado/);
assert.throws(()=>api.parseICG(icg.slice(0,100)),/incompleta/);
assert.throws(()=>api.parseICG(icg.map((r,i)=>i===1?{...r,valor:9}:r)),/escala/);
const terms=api.parseMandatos([...d.mandatos,d.mandatos[0]]);
assert.equal(terms.filter(x=>x.nombre==='Néstor Kirchner').length,1);
assert.equal(terms.filter(x=>x.nombre==='Cristina Fernández de Kirchner').length,2);
assert.equal(api.fullMandate('2023-12-01',terms),null);
assert.equal(api.fullMandate('2024-01-01',terms).nombre,'Javier Milei');
assert.equal(api.monthOfMandate('2024-01-01',api.fullMandate('2024-01-01',terms)),1);
const aligned=api.aligned(icg,terms);
assert.deepEqual(aligned.find(x=>x.term.nombre==='Javier Milei').values[0],{month:1,value:2.60978,date:'2024-01-01'});
assert.equal(aligned.find(x=>x.term.nombre==='Javier Milei').values.find(v=>v.date==='2026-11-01').month,35);
const fiscal=api.parseFiscal(d.fiscal,false);
assert(fiscal.length>=34);
assert(fiscal.some(r=>r[0]==='2026-09-01'));
const payload={data:d.fiscal,meta:[{frequency:'month'},...api.IDS.map(id=>({field:{id,units:'Millones de pesos'}}))]};
assert.equal(api.parseFiscal(payload).length,fiscal.length);
assert.throws(()=>api.parseFiscal({...payload,meta:[...payload.meta].reverse()}),/metadatos/);
assert.equal(api.fits(fiscal,fiscal.slice(0,-1),r=>r[0]),false);
const withGap=api.monthly([icg[0],icg[2]],r=>r.fecha);assert.equal(withGap[1].row,null);
const html=fs.readFileSync('index.html','utf8');
assert.equal((html.match(/class="panel(?: active)?" id="tab-/g)||[]).length,10);
assert.equal((html.match(/class="back-top-ar"/g)||[]).length,10);
assert(html.indexOf('id="indicadoresConfianza"') < html.indexOf('id="indicadoresEconomia"'));
assert(html.indexOf('id="indicadoresEconomia"') < html.indexOf('data-evolc="indicadores"'));
assert(html.indexOf('id="presidenciaHistorica"') < html.indexOf('id="fuentes-indicadores"'));
const panelIndicadores=html.slice(html.indexOf('id="tab-indicadores"'),html.indexOf('id="tab-voto"'));
const navIndicadores=panelIndicadores.slice(0,panelIndicadores.indexOf('</nav>'));
assert(!navIndicadores.includes('Nuevas mediciones'));
assert(navIndicadores.lastIndexOf('irImagen(')===navIndicadores.indexOf("irImagen('fuentes-indicadores')"));
assert(!panelIndicadores.includes('id="lote27-indicadores"'));
assert(/<\/details>\s*<div class="panel-end">/.test(panelIndicadores.slice(panelIndicadores.indexOf('id="fuentes-indicadores"'))));
assert(html.indexOf('id="imagenAntecedentes"') < html.indexOf('id="lote27-imagen"'));
assert(html.indexOf('id="lote27-imagen"') < html.indexOf('id="tab-sl"'));
assert(html.indexOf('id="resultadoFiscal"') < html.indexOf('id="presidenciaHistorica"'));
for(const id of ['elec2027Refresh','icgApiRefresh','fiscalApiRefresh']){
 const match=html.match(new RegExp('<button[^>]+id="'+id+'"[^>]*>'));
 assert(match&&match[0].includes('api-refresh'),id);
}
// Rotulación editorial: mantener conexiones técnicas, quitar jerga de la interfaz.
assert.equal((html.match(/Actualizar datos<\/button>/g)||[]).length,3);
assert(!/Actualizar API|API consultada el|>API (?:Diputados|Senado|ICG|mandatos)</.test(html));
const congresoJs=fs.readFileSync('scripts/elecciones_2027.js','utf8');
const indicadoresJs=fs.readFileSync('scripts/indicadores_api.js','utf8');
assert(congresoJs.includes('note("Corte al "+pretty(t)'));
assert(indicadoresJs.includes("'Corte al '+consultation.format"));
assert(!/Consultando API|API consultada el/.test(congresoJs+indicadoresJs));
const leg=fs.readFileSync('monitor_leg.html','utf8');
assert(leg.includes('class="theme-btn"')&&leg.includes('◐</button>'));
assert(!leg.includes('data-theme-choice='));
console.log('Controles API ICG/fiscal y navegación: OK');
// Mosaicos de economía de diciembre y de otros dirigentes: datos reales del JSON y orden.
const vm=require('node:vm');
const radar=require('../data/radar_data.json');
let out='';
const ctx={esc:x=>String(x??''),fmt:(v,u='')=>Number(v).toLocaleString('es-AR',{maximumFractionDigits:2})+(u==='%'?'%':''),box:{insertAdjacentHTML:(_,s)=>{out+=s}},data:radar};
vm.createContext(ctx);
vm.runInContext(html.slice(html.indexOf('let lote27Economia=[];'),html.indexOf('function renderVotoSecciones('))+
  html.slice(html.indexOf('const ECON_DIC_TITULOS'),html.indexOf('function renderEvolCharts(tab)'))+
  "\nrenderEconomiaDiciembre(box,data.EVOL.indicadores.filter(g=>ECON_DIC_TITULOS.has(g.titulo)),data.LOTE_27DIC.filter(g=>g.tab==='indicadores'));",ctx);
assert.equal((out.match(/<article class="chart-wrap"/g)||[]).length,4);
assert.equal((out.match(/class="dirigentes-tarjeta"/g)||[]).length,14);
for(const v of ['56,2%','45,3%','47,2%','49,1%']) assert(out.includes(v),v);
assert(out.includes('indicadoresEconomiaDiciembre')&&out.includes('Informe original'));
assert(out.includes('<h2 class="sec">Bolsillo y situación económica</h2>'));
assert(out.includes('data-mes="Dic-26" open'));
assert(out.includes('data-mes="Nov-26" id="lote27-indicadores" tabindex="-1">'));
assert(out.indexOf('Diciembre 2026')<out.indexOf('Noviembre 2026'));
const puntuales=radar.LOTE_27DIC.filter(g=>g.tab==='indicadores');
const noviembre=out.slice(out.indexOf('data-mes="Nov-26"'));
assert.equal(puntuales.length,7);
assert.equal((noviembre.match(/class="chart-wrap" open/g)||[]).length,7);
assert.equal((noviembre.match(/<tr>/g)||[]).length,puntuales.reduce((n,g)=>n+g.items.length,0));
for(const g of puntuales){
  assert.equal(noviembre.split('<strong>'+g.titulo+'</strong>').length,2,g.titulo);
  assert(noviembre.includes(g.fuente)&&noviembre.includes('Fuente · N1 '+g.fila_n1));
  for(const r of g.items)assert(noviembre.includes(ctx.fmt(r.valor)+'%'));
}
assert(!out.includes('Mediciones puntuales incorporadas al 27/12'));
out='';
vm.runInContext(html.slice(html.indexOf('function renderDirigentesMosaico'),html.indexOf('// Barras de porcentaje sin normalización'))+
  "\nconst g=data.EVOL.imagen.find(g=>g.titulo==='Imagen de otros dirigentes · series por consultora');renderDirigentesMosaico(box,g.meses,g.filas);",ctx);
assert(out.indexOf('diciembre de 2026')<out.indexOf('noviembre de 2026'));
assert.equal((out.match(/class="dirigentes-pulso-par"/g)||[]).length,5);
for(const v of ['45,7%','51,8%','40,8%','52,3%','38,6%','55,9%','38,1%','56,3%','27,2%','67,8%']) assert(out.includes(v),v);
assert(out.includes('no se calcula variación.'));

// Renovación del respaldo: bloques independientes, sin escritura si nada cambia.
const {renovar}=require('../scripts/renovar_respaldo_api.js');
(async()=>{
  const viejo={...d,icg:d.icg.filter(r=>r.fecha<='2026-11-01')};
  const nuevo=[...viejo.icg,{fecha:'2026-12-01',valor:1.94}];
  const avisos=[];
  const lector=(icg,fiscal)=>async url=>{
    if(url===api.API.icg)return icg;
    if(url===api.API.mandatos)return d.mandatos;
    if(!fiscal)throw Error('HTTP 503');
    return fiscal;
  };
  const warn=m=>avisos.push(m);
  assert.equal(await renovar(viejo,'2026-12-29',lector(viejo.icg,payload),warn),viejo);
  assert.equal(avisos.length,0);
  const r=await renovar(viejo,'2026-12-29',lector(nuevo,null),warn);
  assert.equal(r.icg.at(-1).valor,1.94);
  assert.equal(r.consultas.icg,'2026-12-29');
  assert.equal(r.consultas.fiscal,d.consultas?.fiscal||d.consulta);
  assert.equal(r.fiscal,d.fiscal);
  assert.equal(avisos.length,1);
  assert.equal(await renovar(viejo,'2026-12-29',lector(viejo.icg.slice(0,-1),payload),warn),viejo);
  assert.equal(avisos.length,2);
  console.log('Renovación del respaldo ICG/fiscal: OK');
})().catch(e=>{console.error(e);process.exit(1);});
