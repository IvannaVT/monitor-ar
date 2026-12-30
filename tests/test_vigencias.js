const assert=require('node:assert/strict');
const {ajustarFiscal,vencidos}=require('../scripts/vigencias.js');
const api=require('../scripts/indicadores_api.js');
const base=[
  {id:'fiscal',titulo:'Resultado fiscal',periodo:'2026-09-01',ultimo:'sep-26',vence:'2026-11-25',plazo:{meses_desde_ultimo:2,dia:25}},
  {id:'isn',ultimo:'sep-26',vence:'2026-10-30'},
  {id:'icg',ultimo:'dic-26',vence:'2027-02-03'}
];
const hoy='2026-12-30';
const ids=lista=>vencidos(lista,hoy).map(x=>x.id);
assert.deepEqual(ids(base),['fiscal','isn']);
assert.strictEqual(ajustarFiscal(base,null),base);
assert.deepEqual(ajustarFiscal(base,'2026-08-01'),base);
assert.deepEqual(ajustarFiscal(base,'2026-09-01'),base);
assert.strictEqual(ajustarFiscal(base,'2026-13-01'),base);
const nuevo=ajustarFiscal(base,'2026-11-01');
assert.equal(nuevo[0].ultimo,'nov-26');
assert.equal(nuevo[0].vence,'2027-01-25');
assert.deepEqual(ids(nuevo),['isn']);
assert.equal(base[0].ultimo,'sep-26');
assert.strictEqual(nuevo[2],base[2]);
assert.equal(api.ultimoFiscalCompleto([['2026-09-01',0,-1],['2026-10-01',null,1],['2026-11-01',2,null]]),'2026-09-01');
assert.equal(api.ultimoFiscalCompleto([['2026-09-01',0,-1],['2026-11-01',2,0]]),'2026-11-01');
assert.equal(api.ultimoFiscalCompleto([['2026-09-01',null,1]]),null);
console.log('PASS: vigencias actualizadas solo con períodos fiscales completos y validados');
