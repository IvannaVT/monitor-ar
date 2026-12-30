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
];
for(const [entra,sale] of casos)assert.strictEqual(q(entra).trim(),sale,entra+' → '+q(entra));
console.log('PASS: referencias internas ocultas ('+casos.length+' casos)');
