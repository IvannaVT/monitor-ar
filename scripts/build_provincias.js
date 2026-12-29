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
  return lines.map(line=>{const values=line.split('\t');assert(values.length===header.length,'TSV incompleto: '+values[0]);return Object.fromEntries(header.map((k,i)=>{
    // El TSV exportado puede citar un campo y duplicar comillas internas.
    const v=values[i];return [k,v.startsWith('"')&&v.endsWith('"')?v.slice(1,-1).replace(/""/g,'"'):v];
  }));});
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
// Las tarjetas PBA se forman por identidad documental, pregunta, escenario y
// universo. La tabla de CB (24 universos municipales) es la única excepción.
function pbaSpecs(input,config){
  const groups=new Map();
  for(const r of input.n2){
    const m=classify(r.jurisdiccion,config);
    assert(m?.provincia_canonica==='Buenos Aires'&&['provincia','municipio'].includes(m.ambito),'Jurisdicción PBA no acreditada '+r.fila);
    const cb=r.id_informe==='CBGLOBALDATA_2026_12_GBA';
    const key=JSON.stringify([r.id_informe,r.archivo_fuente_file_id,r.anio,r.mes,r.pregunta_original,r.escenario_electoral,
      ...(cb?[]:[r.jurisdiccion,r.universo,r.muestra,r.tecnica])]);
    if(!groups.has(key))groups.set(key,{id:r.id_informe,titulo:cb?'Diferencial de imagen de intendentes':r.pregunta_original,
      filas:[],pba:true,tabla:cb,nota:cb?'Diferencial informado por CB (imagen positiva menos negativa); lectura por municipio, orden alfabético. Sin variaciones.':'Medición puntual del universo indicado; sin series ni variaciones. Solo categorías registradas en N2.'});
    groups.get(key).filas.push(r.fila);
  }
  const result=[...groups.values()];
  assert(result.filter(g=>g.tabla).length===1,'CB debe formar una única tabla');
  return result.sort((a,b)=>Number(input.n2.find(r=>r.fila===b.filas[0]).mes)-Number(input.n2.find(r=>r.fila===a.filas[0]).mes));
}
// Clasificación editorial para navegar por dimensión (no altera elegibilidad ni universo).
// Ancla: ID permanente de una observación de la pregunta. Cada tarjeta tiene una sola ubicación.
const lecturaPorAncla={
  voto_provincial:['003156','003050','002885','002708','003208','003215','000645','000646','000062'],
  voto_provincial_proyectado:['000068'],
  internas_provinciales:['000074','000079','000206','000213'],
  voto_nacional:['003048','003039','000644'],
  voto_nacional_continuidad:['000643'],
  imagen:['002877','003172','000634','000198'],
  gestion_provincial:['003146','003037','002874','002704','000632'],
  gestion_nacional:['003035','002871','002706','000630'],
  voto_municipal_corte_provincial:['003221'],
  voto_municipal:['000465','000355'],
  continuidad_municipal:['000466'],
  imagen_municipal:['003003','000349','000351'],
  gestion_municipal:['000353'],
  agenda_municipal:['000357'],
  agenda:['003152','000641','000647','000648','000187','000191','000194','000219']
};
const lecturaPorId=new Map(Object.entries(lecturaPorAncla).flatMap(([k,ids])=>ids.map(id=>['N2-'+id,k])));
function lecturaDe(g,items){
  // CB se ordena alfabéticamente al generar, por eso no se usa la primera fila de la tabla ordenada.
  const claves=items.map(r=>lecturaPorId.get(r.id_registro)).filter(Boolean);
  assert(claves.length===1,'Tarjeta sin clasificación editorial única: '+g.id+' '+g.filas[0]);
  return claves[0];
}
function build(){
  const anterior=json('data/bases/provincias_lote_2026-12-28.json'),pba=json('data/bases/provincias_lote_pba_2026-12-29.json'),dcNov=json('data/bases/provincias_lote_pba_complemento_DC_nov.json'),config=json('data/jurisdiccion_canon.json');
  const pbaCompleto={corte:pba.corte,n1:[...pba.n1,...dcNov.n1],n2:[...pba.n2,...dcNov.n2]};
  const input={corte:pba.corte,n1:[...anterior.n1,...pbaCompleto.n1],n2:[...anterior.n2,...pbaCompleto.n2]};
  assert(pba.n1.length===8&&pba.n2.length===145,'Lote PBA incompleto');
  assert(dcNov.n1.length===1&&dcNov.n2.length===52&&dcNov.n1[0].fila===415&&dcNov.n1[0].estado_ficha==='Parcial'&&dcNov.corte===pba.corte,'Complemento DC noviembre incompleto');
  const grupos=[...specs,...pbaSpecs(pbaCompleto,config)];
  const identities=tsv(read('data/bases/nivel2_identidades.tsv')),states=tsv(read('data/bases/nivel2_estado_filas.tsv'));
  const byRow=new Map(identities.map(r=>[Number(r.fila),r])),state=new Map(states.map(r=>[Number(r.fila),r]));
  assert(byRow.size===identities.length&&state.size===states.length&&state.size===byRow.size,'Cobertura de identidades y estados divergente');
  const collision=new Set(),ids=new Set(),unmapped={},excluded={},mapped={};
  const keyFields=['id_informe','id_indicador','categoria_respuesta','dirigente_actor','escenario_electoral','jurisdiccion','universo','anio','mes'];
  const norm=(v,k)=>{const t=String(v||'').normalize('NFC').toUpperCase().trim().replace(/\s+/g,' ');return ['anio','mes'].includes(k)&&/^\d+$/.test(t)?String(Number(t)):t;};
  for(const [i,r] of identities.entries()){
    assert(Number(r.fila)===i+2,'Identidades no consecutivas');assert(r.id_registro&&!ids.has(r.id_registro),'ID repetido '+r.fila);ids.add(r.id_registro);const s=state.get(Number(r.fila));
    assert(s&&['id_registro','estado_fila','duplicado_de'].every(k=>r[k]===s[k]),'Estado divergente '+r.fila);
    if(r.estado_fila==='ok'){const k=JSON.stringify(keyFields.map(f=>norm(r[f],f)));assert(!collision.has(k),'Colisión N2 '+r.fila);collision.add(k);}
    const m=classifyIdentity(r,config),bucket=m===undefined?unmapped:m===null?excluded:mapped;
    bucket[r.jurisdiccion]=(bucket[r.jurisdiccion]||0)+1;
  }
  const rows=new Map(input.n2.map(r=>[r.fila,r]));assert(rows.size===input.n2.length,'Filas N2 repetidas');
  const fichas=new Map(input.n1.map(r=>[r.file_id,r]));assert(fichas.size===input.n1.length,'Fichas N1 repetidas');
  const counts=new Map();for(const r of rows.values()){
    const i=byRow.get(r.fila),f=fichas.get(r.archivo_fuente_file_id);
    assert(i&&f&&keyFields.concat(['archivo_fuente_file_id','id_registro','estado_fila','duplicado_de']).every(k=>String(r[k])===i[k]),'Identidad N2 divergente '+r.fila);
    assert(r.estado_fila==='ok'&&f.capa_analitica==='CONV'&&f.anio===r.anio&&f.mes===r.mes,'N1/N2 no elegible '+r.fila);
    counts.set(f.file_id,(counts.get(f.file_id)||0)+1);
  }
  for(const f of fichas.values())assert(Number(f.n_indicadores_n2)===counts.get(f.file_id),'N1/N2 no reconcilia '+f.fila);
  const used=new Set();const cards=grupos.map(g=>{
    const items=g.filas.map(f=>{const r=rows.get(f);assert(r&&r.id_informe===g.id&&!used.has(f),'Grupo no autorizado '+f);used.add(f);
      const val=Number(r.resultado.replace(',','.'));assert(r.unidad==='%'&&r.resultado!==''&&Number.isFinite(val)&&val>=(g.tabla?-100:0)&&val<=100,'Dato fuera de escala '+f);
      assert(!g.indicador||r.id_indicador===g.indicador,'Indicador divergente '+f);
      assert(!g.escenario||r.escenario_electoral===g.escenario,'Escenario divergente '+f);
      return {...r,valor:val};});
    const first=items[0],f=fichas.get(first.archivo_fuente_file_id),m=classify(first.jurisdiccion,config);
    const comunes=['id_informe','consultora','anio','mes','pregunta_original','archivo_fuente_file_id','escenario_electoral'];
    assert(m&&items.every(r=>comunes.every(k=>r[k]===first[k])),'Mezcla de preguntas o documentos');
    if(g.tabla){
      assert(g.id==='CBGLOBALDATA_2026_12_GBA'&&items.length===24&&new Set(items.map(r=>r.jurisdiccion)).size===24&&
        items.every(r=>r.fila>=3003&&r.fila<=3026&&classify(r.jurisdiccion,config)?.ambito==='municipio'&&classify(r.jurisdiccion,config)?.provincia_canonica==='Buenos Aires'&&r.nivel_comparabilidad===first.nivel_comparabilidad),'Excepción CB inválida');
      items.sort((a,b)=>a.jurisdiccion.localeCompare(b.jurisdiccion,'es'));
    }else{
      assert(items.every(r=>['jurisdiccion','universo',...(g.pba?['muestra','tecnica']:['nivel_comparabilidad'])].every(k=>r[k]===first[k])),'Mezcla de universos o ámbitos');
    }
    if(g.id==='CIRCUITOS_2026_12_CHU')assert(Math.round(items.reduce((a,r)=>a+r.valor,0)*10)===1000,'Control de suma Chubut');
    const agregados_derivados=(g.sumas||[]).map(s=>{
      const componentes=s.filas.map((fila,i)=>{
        const r=items.find(item=>item.fila===fila);
        assert(r&&r.categoria_respuesta===s.categorias[i],'Categoría de suma autorizada divergente '+fila);
        return {fila:r.fila,id_registro:r.id_registro,categoria:r.categoria_respuesta,valor:r.valor};
      });
      return {etiqueta:s.etiqueta,valor:Math.round(componentes.reduce((total,r)=>total+r.valor,0)*10)/10,unidad:'%',componentes,autorizacion:'Ivanna · 28/12/2026'};
    });
    const dcParcial=g.id==='DCCONSULTORES_2026_11_PBA';
    return {id_informe:g.id,titulo:g.titulo,lectura:lecturaDe(g,items),nota:dcParcial?'Ficha parcial: solo láminas cargadas en N2. Mes nominal del informe; fecha de publicación no acreditada. Muestra no probabilística; margen declarado, no inferencia probabilística.':g.nota,...(dcParcial?{estado_ficha:f.estado_ficha}:{}),provincia_canonica:m.provincia_canonica,ambito:m.ambito,jurisdiccion:g.tabla?'24 municipios del Gran Buenos Aires':first.jurisdiccion,
      comparabilidad:g.pba?[...new Set(items.map(r=>r.nivel_comparabilidad))].join(' / '):first.nivel_comparabilidad,consultora:first.consultora,anio:first.anio,mes:first.mes,
      universo:g.tabla?'Universo específico de cada municipio; ver tabla':first.universo,muestra:g.tabla?f.muestra:first.muestra,tecnica:g.tabla?f.tecnica:first.tecnica,
      ...(g.tabla?{tabla_municipal:true}:{}),...(g.pba?{comparabilidades:[...new Set(items.map(r=>r.nivel_comparabilidad))]}:{}),
      tipo_muestra:f.tipo_muestra,margen_error:f.margen_error,nivel_confianza:f.nivel_confianza,fecha_publicacion:f.fecha_publicacion,campo_inicio:f.fecha_campo_inicio,campo_fin:f.fecha_campo_fin,
      fuente:f.link,fila_n1:f.fila,pregunta:first.pregunta_original,escenario:first.escenario_electoral,items:items.map(r=>({fila:r.fila,id_registro:r.id_registro,id_indicador:r.id_indicador,categoria:r.categoria_respuesta,valor:r.valor,unidad:r.unidad,observaciones:r.observaciones,...(g.pba?{actor:r.dirigente_actor,comparabilidad:r.nivel_comparabilidad}:{}),
        ...(g.tabla?{jurisdiccion:r.jurisdiccion,universo:r.universo,muestra:r.muestra,tecnica:r.tecnica,unidad_presentacion:'pp'}:{})})), ...(agregados_derivados.length?{agregados_derivados}: {})};
  });
  assert(used.size===rows.size,'Fila N2 sin tarjeta');assert(new Set(cards.flatMap(c=>c.items.map(r=>r.id_registro))).size===rows.size,'id_registro repetido en tarjetas');
  return {data:{corte:input.corte,tarjetas:cards},report:{corte:input.corte,filas_n2:identities.length,mapeadas:mapped,excluidas:excluded,sin_mapear:unmapped}};
}
function main(){const {data,report}=build();for(const [p,val] of [['data/provincias_data.json',data],['docs/jurisdiccion_sin_mapear.json',report]]){
  const output=JSON.stringify(val,null,2)+'\n';if(process.argv.includes('--check'))assert(read(p)===output,'Salida desactualizada '+p);else fs.writeFileSync(path.join(ROOT,p),output);
}console.log('Provincias OK: '+data.tarjetas.length+' tarjetas; '+report.filas_n2+' identidades; '+Object.keys(report.sin_mapear).length+' valores sin mapear');}
if(require.main===module)main();module.exports={build,classify,classifyIdentity,tsv};
