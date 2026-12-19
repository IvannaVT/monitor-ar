const assert=require("node:assert/strict");
const E=require("../scripts/elecciones_2027.js");
const D=require("../data/congreso_2027.json");
const M=require("../data/congreso_2027_mapa.json");
assert.equal(D.corte,"2026-12-19");
for(const k of ["diputados","senadores"]){
  E.validate(D[k],k);
  assert.equal(E.blocks(D[k]).reduce((a,b)=>a+b.total,0),D[k].length);
  assert.equal(E.blocks(D[k]).reduce((a,b)=>a+b.renueva,0),k==="diputados"?130:24);
  assert.throws(()=>E.validate(D[k].slice(1),k));
  const dup=D[k].slice();dup[1]=dup[0];assert.throws(()=>E.validate(dup,k));
}
assert.equal(D.diputados.filter(r=>r.bloque==="La Libertad Avanza"&&r.renueva).length,39);
assert.equal(D.senadores.filter(r=>r.bloque==="La Libertad Avanza"&&r.renueva).length,2);
const discrep=D.senadores.filter(r=>r.discrepancia);
assert.equal(discrep.length,1);assert.equal(discrep[0].id,"576");assert.equal(discrep[0].finApi,"2029-12-09");
assert.equal(new Set(M.paths.map(p=>p.provincia)).size,24);
assert.ok(E.PROVINCES.every(p=>M.paths.some(g=>g.provincia===p&&g.path.startsWith("M"))));
assert.throws(()=>E.parse([],"senadores","2026-12-19"));
assert.throws(()=>E.parse([],"senadores","2027-12-10"));
console.log("Controles Congreso 2027: OK");
