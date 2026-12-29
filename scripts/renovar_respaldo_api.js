/* Renueva data/indicadores_api.json, el respaldo que usa la página si falla la consulta
   en vivo. Mismos controles que el navegador (indicadores_api.js). Cada bloque es
   independiente: si uno falla se conserva el anterior y se avisa. Sólo escribe cuando
   cambian los datos, para no publicar el sitio por una fecha de consulta. */
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const api=require('./indicadores_api.js');
const FILE=path.join(__dirname,'..','data','indicadores_api.json');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);

async function get(url){
  const res=await fetch(url,{signal:AbortSignal.timeout(45000)});
  if(!res.ok)throw Error('HTTP '+res.status);
  return res.json();
}
async function renovar(doc,today,read=get,warn=console.log){
  const out={...doc,consultas:{icg:doc.consulta,fiscal:doc.consulta,...doc.consultas}};
  let changed=false;
  const block=async(name,fn)=>{
    try{if(await fn()){out.consultas[name]=today;changed=true;}}
    catch(e){warn('::warning::Respaldo '+name+' sin renovar: '+e.message);}
  };
  await block('icg',async()=>{
    const [i,m]=await Promise.all([read(api.API.icg),read(api.API.mandatos)]);
    const icg=api.parseICG(i),mandatos=api.parseMandatos(m);
    const prior=api.parseICG(doc.icg);
    if(!api.fits(prior,icg,r=>r.fecha))throw Error('respuesta más corta o anterior al respaldo');
    if(same(prior,icg)&&same(api.parseMandatos(doc.mandatos),mandatos))return false;
    out.icg=icg;out.mandatos=mandatos;return true;
  });
  await block('fiscal',async()=>{
    const fiscal=api.parseFiscal(await read(api.API.fiscal)),prior=api.parseFiscal(doc.fiscal,false);
    if(!api.fits(prior,fiscal,r=>r[0]))throw Error('respuesta más corta o anterior al respaldo');
    if(same(prior,fiscal))return false;
    out.fiscal=fiscal;return true;
  });
  return changed?out:doc;
}
module.exports={renovar};
if(require.main===module)(async()=>{
  const doc=JSON.parse(fs.readFileSync(FILE,'utf8'));
  const today=new Intl.DateTimeFormat('sv-SE',{timeZone:'America/Argentina/Buenos_Aires'}).format(new Date());
  const out=await renovar(doc,today);
  if(out===doc){console.log('Respaldo sin cambios.');return;}
  fs.writeFileSync(FILE,JSON.stringify(out,null,2)+'\n');
  console.log('Respaldo renovado: ICG hasta '+out.icg.at(-1).fecha+', fiscal hasta '+out.fiscal.at(-1)[0]);
})();
