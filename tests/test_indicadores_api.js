'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const api=require('../scripts/indicadores_api.js');
const d=require('../data/indicadores_api.json');
const icg=api.parseICG(d.icg);
assert.equal(icg.length,301);
assert.equal(icg[0].fecha,'2001-11-01');
assert.equal(icg.at(-1).fecha,'2026-11-01');
assert.equal(icg.at(-1).valor,2.035244);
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
assert.equal(aligned.find(x=>x.term.nombre==='Javier Milei').values.at(-1).month,35);
const fiscal=api.parseFiscal(d.fiscal,false);
assert.equal(fiscal.length,34);
assert.deepEqual(fiscal.at(-1),['2026-09-01',1427640,977173.4]);
const payload={data:d.fiscal,meta:[{frequency:'month'},...api.IDS.map(id=>({field:{id,units:'Millones de pesos'}}))]};
assert.equal(api.parseFiscal(payload).length,34);
assert.throws(()=>api.parseFiscal({...payload,meta:[...payload.meta].reverse()}),/metadatos/);
assert.equal(api.fits(fiscal,fiscal.slice(0,-1),r=>r[0]),false);
const withGap=api.monthly([icg[0],icg[2]],r=>r.fecha);assert.equal(withGap[1].row,null);
const html=fs.readFileSync('index.html','utf8');
assert.equal((html.match(/class="panel(?: active)?" id="tab-/g)||[]).length,9);
assert.equal((html.match(/class="back-top-ar"/g)||[]).length,9);
assert(html.indexOf('id="presidenciaHistorica"')>html.indexOf('data-fin="indicadores"'));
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
// Ajustes de lectura solicitados el 22/12: el orden de la evidencia y la navegación no cambian datos.
assert(!html.includes('corte general'));
assert(!html.includes('id="corteGeneral"'));
assert(html.includes('id="cortePie"'));
assert(html.indexOf('id="resultadoFiscal"')>html.indexOf('data-fin="indicadores"'));
assert(html.indexOf('id="resultadoFiscal"')<html.indexOf('id="presidenciaHistorica"'));
assert(html.indexOf('id="chartParDesG"')<html.indexOf('id="parTabFav"'));
assert(html.indexOf('id="chartParDesG"')<html.indexOf('id="parTabDes"'));
const sl=html.slice(html.indexOf('id="tab-sl"'),html.indexOf('id="tab-gap"'));
assert(sl.indexOf('Fuentes secundarias identificadas. Lectura documental;')>sl.indexOf('id="slNovedades"'));
assert(sl.indexOf('La actividad y el sentimiento en redes no miden')>sl.indexOf('id="slNovedades"'));
const panels=['2027','indicadores','voto','imagen','sl','gap','caba','semaforo','agenda'];
for(const id of panels){
 const start=html.indexOf('id="tab-'+id+'"'),end=html.indexOf('</section>',start);
 assert(start>=0&&end>start);
 assert(/<nav class="(?:imagen|e27)-nav"/.test(html.slice(start,end)),id);
}
for(const match of html.matchAll(/onclick="irImagen\('([^']+)'\)"/g)){
 assert(html.includes('id="'+match[1]+'"'),'Ancla ausente: '+match[1]);
}
assert(html.includes('ICG = Índice de Confianza en el Gobierno'));
assert(html.includes('data-siglas="true"'));
console.log('Controles API ICG/fiscal y navegación: OK');
