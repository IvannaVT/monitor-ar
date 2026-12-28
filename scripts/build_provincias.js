/* Generación aislada de la vista territorial, sin tocar Radar ni las bases maestras. */
const fs=require('node:fs'),path=require('node:path');
const ROOT=path.resolve(__dirname,'..');
const read=p=>fs.readFileSync(path.join(ROOT,p),'utf8');
const json=p=>JSON.parse(read(p));
const assert=(cond,msg)=>{if(!cond)throw Error(msg);};
// TSV de identidades: preservar los campos originales (incluidos vacíos finales).
function tsv(text){
  const lines=text.replace(/\r\n/g,'\n').split('\n').filter(Boolean);
  const header=lines.shift().split('\t');
  return lines.map(line=>{const values=line.split('\t');assert(values.length===header.length,'TSV incompleto: '+values[0]);return Object.fromEntries(header.map((k,i)=>[k,values[i]]));});
}
function classify(value,config){
  if(Object.hasOwn(config.equivalencias,value))return config.equivalencias[value];
  if(config.excluir.includes(value)||/^(Nacional|Internacional|Regi[oó]n)(?:$|[\s(—–/\-])/.test(value))return null;
  return undefined;
}
function classifyIdentity(r,config){
  // La región de un índice de muestra nacional no constituye un estudio territorial.
  if(['ICC_CIF_CABA','ICC_CIF_GBA','ICC_CIF_INTERIOR'].includes(r.id_indicador)||
      (r.id_indicador==='ICG_DITELLA_TOTAL'&&r.categoria_respuesta.startsWith('Índice total - corte ')))return null;
  return classify(r.jurisdiccion,config);
}
const specs=[
  {id:'CIRCUITOS_2026_12_CHU',titulo:'Voto a gobernador',filas:[3156,3157,3158,3159,3160,3161,3162],escenario:'CIRCUITOS_ESC_GOB_CHU_DIC26',nota:'Escenario hipotético; no es resultado electoral.'},
  {id:'CIRCUITOS_2026_12_CHU',titulo:'Evaluación de gestión provincial',filas:[3146,3147,3148,3149,3150,3151],indicador:'GESTION_PROVINCIAL_EVALUACION_CHU',nota:'Se muestran las seis categorías originales y los agrupados autorizados como lectura complementaria. No equivale a aprobación/desaprobación.',sumas:[{etiqueta:'Muy buena + Buena',filas:[3146,3147],categorias:['Muy buena','Buena']},{etiqueta:'Mala + Muy mala',filas:[3149,3150],categorias:['Mala','Muy mala']}]},
  {id:'CIRCUITOS_2026_12_CHU',titulo:'Acuerdo con el modelo económico de Milei',filas:[3152,3153,3154,3155],indicador:'MODELO_ECONOMICO_MILEI_ACUERDO_CHU',nota:'Pregunta específica sobre el modelo económico; no es imagen ni gestión nacional.'},
  {id:'SIRI_ORTEGA_2026_12_MDZ',titulo:'Voto a gobernador',filas:[3050,3051,3052,3053],escenario:'SIRI_ORTEGA_ESC_GOB_MDZ_DIC26',nota:'Excluye indecisos, blanco e impugnado. Solo Gran Mendoza; sin variación contra octubre.'},
  {id:'SIRI_ORTEGA_2026_12_MDZ',titulo:'Voto presidencial',filas:[3048,3049],escenario:'SIRI_ORTEGA_ESC_PRES_MDZ_DIC26',nota:'Excluye indecisos, blanco e impugnado. Solo Gran Mendoza; sin variación contra octubre.'},
  {id:'DOXADATA_2026_12_SFE',titulo:'Gestión provincial · Maximiliano Pullaro',filas:[3037,3038],nota:'Solo categorías registradas en N2; no completar residuales.'},
  {id:'DOXADATA_2026_12_SFE',titulo:'Voto presidencial',filas:[3039,3040,3041,3042,3043,3044,3045,3046,3047],escenario:'DOXA_ESC_PRES_SFE_DIC26',nota:'Escenario provincial; no extrapolar al país.'},
  {id:'DOXADATA_2026_12_SFE',titulo:'Evaluación de gestión nacional · corte Santa Fe',filas:[3035,3036],nota:'Respuestas del universo provincial; no integra Gestión nacional. Solo categorías registradas en N2.'}
];
function build(){
  const input=json('data/bases/provincias_lote_2026-12-28.json'),config=json('data/jurisdiccion_canon.json');
  const identities=tsv(read('data/bases/nivel2_identidades.tsv')),states=tsv(read('data/bases/nivel2_estado_filas.tsv'));
  const byRow=new Map(identities.map(r=>[Number(r.fila),r])),state=new Map(states.map(r=>[Number(r.fila),r]));
  assert(byRow.size===identities.length&&state.size===states.length&&state.size===byRow.size,'Cobertura de identidades y estados divergente');
  const collision=new Set(),unmapped={},excluded={},mapped={};
  const keyFields=['id_informe','id_indicador','categoria_respuesta','dirigente_actor','escenario_electoral','jurisdiccion','universo','anio','mes'];
  const norm=(v,k)=>{const t=String(v||'').normalize('NFC').toUpperCase().trim().replace(/\s+/g,' ');return ['anio','mes'].includes(k)&&/^\d+$/.test(t)?String(Number(t)):t;};
  for(const [i,r] of identities.entries()){
    assert(Number(r.fila)===i+2,'Identidades no consecutivas');const s=state.get(Number(r.fila));
    assert(s&&['id_registro','estado_fila','duplicado_de'].every(k=>r[k]===s[k]),'Estado divergente '+r.fila);
    if(r.estado_fila==='ok'){const k=JSON.stringify(keyFields.map(f=>norm(r[f],f)));assert(!collision.has(k),'Colisión N2 '+r.fila);collision.add(k);}
    const m=classifyIdentity(r,config),bucket=m===undefined?unmapped:m===null?excluded:mapped;
    bucket[r.jurisdiccion]=(bucket[r.jurisdiccion]||0)+1;
  }
  const rows=new Map(input.n2.map(r=>[r.fila,r]));assert(rows.size===input.n2.length,'Filas N2 repetidas');
  const fichas=new Map(input.n1.map(r=>[r.file_id,r]));
  const counts=new Map();for(const r of rows.values()){
    const i=byRow.get(r.fila),f=fichas.get(r.archivo_fuente_file_id);
    assert(i&&f&&keyFields.concat(['archivo_fuente_file_id','id_registro','estado_fila','duplicado_de']).every(k=>String(r[k])===i[k]),'Identidad N2 divergente '+r.fila);
    assert(r.estado_fila==='ok'&&f.capa_analitica==='CONV'&&f.anio===r.anio&&f.mes===r.mes,'N1/N2 no elegible '+r.fila);
    counts.set(f.file_id,(counts.get(f.file_id)||0)+1);
  }
  for(const f of fichas.values())assert(Number(f.n_indicadores_n2)===counts.get(f.file_id),'N1/N2 no reconcilia '+f.fila);
  const used=new Set();const cards=specs.map(g=>{
    const items=g.filas.map(f=>{const r=rows.get(f);assert(r&&r.id_informe===g.id&&!used.has(f),'Grupo no autorizado '+f);used.add(f);
      const val=Number(r.resultado.replace(',','.'));assert(r.unidad==='%'&&r.resultado!==''&&Number.isFinite(val)&&val>=0&&val<=100,'Dato fuera de escala '+f);
      assert(!g.indicador||r.id_indicador===g.indicador,'Indicador divergente '+f);
      assert(!g.escenario||r.escenario_electoral===g.escenario,'Escenario divergente '+f);
      return {...r,valor:val};});
    const first=items[0],f=fichas.get(first.archivo_fuente_file_id),m=classify(first.jurisdiccion,config);
    assert(m&&items.every(r=>['jurisdiccion','universo','pregunta_original','nivel_comparabilidad','archivo_fuente_file_id','escenario_electoral'].every(k=>r[k]===first[k])),'Mezcla de preguntas o ámbitos');
    if(g.id==='CIRCUITOS_2026_12_CHU')assert(Math.round(items.reduce((a,r)=>a+r.valor,0)*10)===1000,'Control de suma Chubut');
    const agregados_derivados=(g.sumas||[]).map(s=>{
      const componentes=s.filas.map((fila,i)=>{
        const r=items.find(item=>item.fila===fila);
        assert(r&&r.categoria_respuesta===s.categorias[i],'Categoría de suma autorizada divergente '+fila);
        return {fila:r.fila,id_registro:r.id_registro,categoria:r.categoria_respuesta,valor:r.valor};
      });
      return {etiqueta:s.etiqueta,valor:Math.round(componentes.reduce((total,r)=>total+r.valor,0)*10)/10,unidad:'%',componentes,autorizacion:'Ivanna · 28/12/2026'};
    });
    return {id_informe:g.id,titulo:g.titulo,nota:g.nota,provincia_canonica:m.provincia_canonica,ambito:m.ambito,jurisdiccion:first.jurisdiccion,
      comparabilidad:first.nivel_comparabilidad,consultora:first.consultora,anio:first.anio,mes:first.mes,universo:first.universo,muestra:first.muestra,tecnica:first.tecnica,
      tipo_muestra:f.tipo_muestra,margen_error:f.margen_error,nivel_confianza:f.nivel_confianza,fecha_publicacion:f.fecha_publicacion,campo_inicio:f.fecha_campo_inicio,campo_fin:f.fecha_campo_fin,
      fuente:f.link,fila_n1:f.fila,pregunta:first.pregunta_original,escenario:first.escenario_electoral,items:items.map(r=>({fila:r.fila,id_registro:r.id_registro,id_indicador:r.id_indicador,categoria:r.categoria_respuesta,valor:r.valor,unidad:r.unidad,observaciones:r.observaciones})),...(agregados_derivados.length?{agregados_derivados}: {})};
  });
  assert(used.size===rows.size,'Fila N2 sin tarjeta');
  return {data:{corte:input.corte,tarjetas:cards},report:{corte:input.corte,filas_n2:identities.length,mapeadas:mapped,excluidas:excluded,sin_mapear:unmapped}};
}
function main(){const {data,report}=build();for(const [p,val] of [['data/provincias_data.json',data],['docs/jurisdiccion_sin_mapear.json',report]]){
  const output=JSON.stringify(val,null,2)+'\n';if(process.argv.includes('--check'))assert(read(p)===output,'Salida desactualizada '+p);else fs.writeFileSync(path.join(ROOT,p),output);
}console.log('Provincias OK: '+data.tarjetas.length+' tarjetas; '+report.filas_n2+' identidades; '+Object.keys(report.sin_mapear).length+' valores sin mapear');}
if(require.main===module)main();module.exports={build,classify,classifyIdentity,tsv};
