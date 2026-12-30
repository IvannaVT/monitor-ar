const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync(require('node:path').join(__dirname,'../index.html'),'utf8');
const js = html.slice(html.indexOf('function placeEndLabels('),html.indexOf('function lastPts('));
const ctx = vm.createContext({assert});
vm.runInContext(js + `
  for(const ys of [[62,66],[0,0],[99,99],[15,15,15],[20,70],[70,20]]){
    const original=ys.map((y,index)=>({index,y}));
    const placed=placeEndLabels(original,8,92,16);
    assert.equal(placed.length,ys.length);
    assert(placed.every((p,i)=>p.labelY>=8&&p.labelY<=92&&(!i||p.labelY-placed[i-1].labelY>=16)));
    assert(placed.every(p=>p.y===ys[p.index]));
    assert(original.every(p=>!('labelY' in p)));
  }
  assert.equal(placeEndLabels([],8,92,16).length,0);
  const sample='Bajos ingresos / pérdida de poder adquisitivo';
  const lines=wrapChartLabel(sample,16,t=>t.length);
  assert.equal(lines.join(' '),sample);
  assert(lines.every(line=>line.length<=16));
  assert.equal(wrapChartLabel('abcdefghijklmnop',5,t=>t.length).join(''),'abcdefghijklmnop');
`,ctx);
assert(html.includes('#icgDetalle .voto-pista{position:relative;height:9px'));
assert(html.includes('Δ mes = variación mensual informada.'));
assert.equal((html.match(/onResize:resizeHorizontalBars/g)||[]).length,3);
assert.equal((html.match(/callback:horizontalBarTick/g)||[]).length,3);
console.log('OK visualización: separación de etiquetas, extremos, texto íntegro y reutilización de barras');

const D=require('../data/radar_data.json');
const destinos=['indicadores','indicadores-tem','imagen','voto','agenda','semaforo','sl'];
const hosts=Object.fromEntries([...destinos.map(t=>'lote30-'+t),'hallazgosExplorar30','slCatalogo30','provinciasCards','provinciasEstado'].map(id=>[id,{innerHTML:'',textContent:'',hidden:true}]));
const ctx30=vm.createContext({assert,D,hosts,document:{getElementById:id=>hosts[id]||null},esc:s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))});
vm.runInContext(html.match(/function quitarRefN2\(s\)\{[\s\S]*?\n\}/)[0]+html.slice(html.indexOf('let lote30Territorio='),html.indexOf('let lote27Economia='))+html.slice(html.indexOf('function renderProvincias('),html.indexOf('function initProvincias('))+`
  renderLote30(D.LOTE_30DIC);
  renderCatalogoSL30(D);
  renderProvincias({},'CABA');
  const rows=Object.values(hosts).flatMap(h=>[...h.innerHTML.matchAll(/data-id-registro="(N2-[0-9]+)"/g)].map(m=>m[1]));
  assert.equal(rows.length,301);
  assert.equal(new Set(rows).size,301);
  assert(!hosts['lote30-voto'].innerHTML.includes('data-jurisdiccion="CABA"'));
  assert(hosts['provinciasCards'].innerHTML.includes('CABA · intención de voto local'));
  assert.equal((hosts['provinciasCards'].innerHTML.match(/data-id-registro=/g)||[]).length,16);
  assert(hosts['lote30-sl'].innerHTML.includes('131.800'));
  assert(hosts['lote30-indicadores-tem'].innerHTML.includes('TEM'));
  assert(hosts['lote30-agenda'].innerHTML.includes('Proyección del informe'));
  assert(hosts['lote30-imagen'].innerHTML.includes('base de cálculo no publicada'));
  assert(hosts.slCatalogo30.innerHTML.includes('Listado de informes registrados')&&hosts.slCatalogo30.innerHTML.includes('SUSTANTIVA')&&hosts.slCatalogo30.innerHTML.includes('Data to Decide'));
  assert(hosts.hallazgosExplorar30.innerHTML.includes('Encuestas (CONV)')&&hosts.hallazgosExplorar30.innerHTML.includes('Conversación digital (SL)'));
`,ctx30);
console.log('OK lote 30/12: 301 filas visibles sin duplicar, voto CABA separado, SL y TEM aislados');
