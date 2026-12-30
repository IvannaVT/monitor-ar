const assert=require('node:assert');
const fs=require('node:fs');
const html=fs.readFileSync(require('node:path').join(__dirname,'..','index.html'),'utf8');
const src=html.match(/function quitarRefN2\(s\)\{[\s\S]*?\n\}/)[0];
const q=new Function(src+';return quitarRefN2')();
const casos=[
  ['Reputación Digital · nov-26 · N2 fila 1292','Reputación Digital · nov-26'],
  ['N2 fila 77 · campo 1–5/9','campo 1–5/9'],
  ['aprobación 36% (N2 fila 1943). Sin serie','aprobación 36%. Sin serie'],
  ['(filas N2 2032–2034). No se agrega','. No se agrega'],
  ['58,0% equivocado (N2 1464 y 1463).','58,0% equivocado.'],
  ['imagen N2·1093 · gestión N2·1095',''],
  ['N2 filas 1380, 1381 · tramos','tramos'],
  ['N2 fila 12, 30% de apoyo','30% de apoyo'],
  ['Fuente del informe · 2026','Fuente del informe · 2026'],
  ['N2 fila 1086 · N2-001086',''],
  ['N2-003163',''],
  ['N1-000521 · campo 9–16 dic','campo 9–16 dic'],
  ['N2: fila 123',''],
  ['N2 FILA 123 · reserva: campo 1/12','reserva: campo 1/12'],
  ['Fuente del informe N2-003163 · 49,76%','Fuente del informe · 49,76%'],
  ['imagen ↗ · gestión ↗','imagen ↗ · gestión ↗'],
];
for(const [entra,sale] of casos)assert.strictEqual(q(entra).trim(),sale,entra+' → '+q(entra));
assert(html.includes("lk(a.img_link,'imagen ↗')")&&html.includes("lk(a.ges_link,'gestión ↗')"),'enlaces de evidencia legibles');
assert(html.includes("else el.removeAttribute(a)"),'tooltip vacío eliminado');
console.log('PASS: referencias internas ocultas ('+casos.length+' casos)');
