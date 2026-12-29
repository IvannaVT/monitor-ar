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
