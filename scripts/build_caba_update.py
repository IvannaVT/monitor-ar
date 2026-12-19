"""Proyección CABA 19/12/2026: mediciones puntuales, no series inferidas."""
import csv, json
from pathlib import Path
from check_colisiones_n2 import exigir_sin_colisiones
ROOT=Path(__file__).resolve().parents[1]
def build(historical=None):
    exigir_sin_colisiones()
    base=ROOT/'data/bases'
    with (base/'nivel2_extracto_caba.tsv').open() as f: rows=list(csv.DictReader(f,delimiter='\t'))
    with (base/'nivel2_identidades.tsv').open() as f: ids={r['id_registro']:r for r in csv.DictReader(f,delimiter='\t')}
    for r in rows:
        a=ids[r['id_registro']]
        assert all(r[k]==a[k] for k in ('fila','id_informe','mes','anio','id_indicador','dirigente_actor','jurisdiccion','estado_fila','categoria_respuesta'))
        assert r['estado_fila']=='ok'
    dc=[r for r in rows if r['id_informe']=='DCCONSULTORES_2026_11_CABA']
    assert len(dc)==54
    def point(r):return {'v':float(r['resultado'].replace(',','.')),'fila':int(r['fila']),'id':r['id_registro']}
    def name(r):
        return {'HORACIO R. LARRETA':'Horacio Rodríguez Larreta','PILAR RAMIREZ':'Pilar Ramírez'}.get(r['dirigente_actor'].upper(),r['dirigente_actor'].title())
    img={}
    out={}
    for r in dc:
        ind=r['id_indicador']
        if ind.startswith('IMG_'):
            k='pos' if '_POSITIVA_' in ind else 'neg' if '_NEGATIVA_' in ind else None
            if k:
                o=img.setdefault(name(r),{'nombre':name(r)})
                assert k not in o
                o[k]=point(r)
        if ind.startswith('POTENCIAL_OUTSIDER_'):
            k=next(k for k in ('LO_VOTO','PODRIA_VOTARLO','NUNCA_LO_VOTARIA') if '_'+k+'_' in ind)
            o=out.setdefault(name(r),{'nombre':name(r)})
            assert k not in o
            o[k]=point(r)
    assert len(img)==12 and all({'pos','neg'}<=v.keys() for v in img.values())
    assert len(out)==8 and all({'LO_VOTO','PODRIA_VOTARLO','NUNCA_LO_VOTARIA'}<=v.keys() for v in out.values())
    aresco=[r for r in rows if r['id_informe']=='ARESCO_2026_07_CABA']
    assert len(aresco)==2
    p=ROOT/'data/caba_data.json'; j=historical if historical is not None else json.loads(p.read_text())
    j['imagen_nov']=list(img.values())
    j['outsiders_nov']=list(out.values())
    j['balance_milei_nov']=point(next(r for r in dc if r['id_indicador']=='IMG_JAVIER_MILEI_BALANCE_CABA_DC'))
    j['gestion_aresco_jul']={'positiva':point(next(r for r in aresco if '_POSITIVA_' in r['id_indicador'])),'negativa':point(next(r for r in aresco if '_NEGATIVA_' in r['id_indicador'])),'reserva':'Fuente secundaria: Parlamentario y Perfil; discrepancia en denominación imagen/gestión. Original no localizado. No es una serie.'}
    j['gestion_aresco_jul']['tecnica']='Mixta: 900 CATI + 1.100 online (Aresco Instant Research Online)'
    exp=[r for r in rows if r['id_informe']=='EXPLANANS_2026_12_NAC']
    assert len(exp)==39 and all(r['jurisdiccion']=='CABA (apertura territorial de la encuesta nacional)' and r['nivel_comparabilidad'].startswith('MEDIA') for r in exp)
    bloques=[
        ('Valoración de la gestión nacional (escala 1–10)',2815,2817,5),
        ('Situación del bolsillo',2818,2820,12),
        ('Responsable de la crisis',2821,2825,17),
        ('Presidencial 2027 · primera vuelta · escenario 1',2826,2834,23),
        ('Presidencial 2027 · primera vuelta · escenario 2',2835,2841,26),
        ('Balotaje Milei–Kicillof',2842,2845,31),
        ('Balotaje Milei–Massa',2846,2849,34),
        ('Balotaje Bullrich–Kicillof',2850,2853,37),
    ]
    grupos=[]
    for titulo,ini,fin,pag in bloques:
        datos=[dict(point(r),categoria=r['categoria_respuesta'],unidad=r['unidad'],indicador=r['id_indicador']) for r in exp if ini<=int(r['fila'])<=fin]
        assert len(datos)==fin-ini+1
        assert abs(sum(p['v'] for p in datos if p['fila']!=2817)-100)<0.05
        grupos.append(dict(titulo=titulo,lamina=pag,puntos=datos))
    j['explanans_caba_dic']=dict(mes='Diciembre 2026',jurisdiccion=exp[0]['jurisdiccion'],universo=ids[exp[0]['id_registro']]['universo'],muestra='7,0% de la composición muestral nacional (7.936 casos nacionales); casos y margen propios de CABA no informados.',comparabilidad='MEDIA',serie=False,archivo=ids[exp[0]['id_registro']]['archivo_fuente_file_id'],grupos=grupos)
    sv=[r for r in rows if r['id_informe']=='SURVEI_2026_11_CABA']
    assert len(sv)==17 and all(r['jurisdiccion']=='CABA' and r['nivel_comparabilidad'].startswith('MEDIA') and r['tema']=='Política y elecciones' for r in sv)
    sv_grupos=[]
    for titulo,ind,n in (
        ('Escenario 1 · candidatos individuales','VOTO_CABA_JEFATURA_GOBIERNO_ESCENARIO_NOV_SURVEI',10),
        ('Escenario 2 · espacios políticos','VOTO_CABA_ESPACIO_2027_SURVEI',7),
    ):
        sr=[r for r in sv if r['id_indicador']==ind]
        assert len(sr)==n and len({r['categoria_respuesta'] for r in sr})==n
        assert len({ids[r['id_registro']]['escenario_electoral'] for r in sr})==1
        puntos=[dict(point(r),categoria=r['categoria_respuesta'],unidad=r['unidad'],indicador=r['id_indicador']) for r in sr]
        assert abs(sum(p['v'] for p in puntos)-100)<0.05
        sv_grupos.append(dict(titulo=titulo,puntos=puntos))
    j['survei_nov']=dict(mes='Noviembre 2026',campo='13–18/11',muestra='440 casos',universo='No informado',tecnica='No informada',margen='No informado',comparabilidad='MEDIA',serie=False,tema='Política y elecciones',fuente='Sección Ciudad · 28/11/2026',url='https://seccionciudad.com.ar/encuesta-jefe-gobierno-caba-2027-jorge-macri-santoro/',grupos=sv_grupos)
    outsiders_temas={r['tema'] for r in dc if r['id_indicador'].startswith('POTENCIAL_OUTSIDER_')}
    assert outsiders_temas=={'Política y elecciones'}
    j['outsiders_tema']=outsiders_temas.pop()
    j['imagen_elegible_longitudinal']=False
    j['corte_revision']='2026-12-19'
    for c in j['cobertura']:
        if c['consultora']=='DC Consultores':
            for i in c['informes']:
                if i['mes']=='Nov':
                    i['carga']='Voto, Jefatura, imagen, emociones, probabilidad y potencial electoral de outsiders'
                    i['serie']='Imagen: no elegible longitudinalmente (falta octubre); medición de noviembre disponible.'
                if i['mes']=='Sep':i['serie']='Imagen: medición aislada; sin octubre acreditado.'
        if c['consultora']=='IDECBA':c['informes'][0]['mes']='Abr–Nov'
        if c['consultora']=='CB Global Data':
            for i in c['informes']:
                if i['mes']=='Sep':
                    i['muestra']='1.115 · ±2,9%'
    if not any(c['consultora']=='Aresco' for c in j['cobertura']):
        j['cobertura'].append({'consultora':'Aresco','tipo':'CONV','informes':[{'mes':'Jul','campo':'13–16/07','muestra':'2.000 · margen no informado','carga':'Valoración de gestión porteña (fuente secundaria con reserva)','estado':'Parcial','serie':'Medición puntual; original sin localizar.'}]})
    for c in j['cobertura']:
        if c['consultora']=='Aresco':c['informes'][0]['muestra']='2.000 · 900 CATI + 1.100 online · margen no informado'
    if not any(c['consultora']=='Explanans (apertura CABA)' for c in j['cobertura']):
        j['cobertura'].append({'consultora':'Explanans (apertura CABA)','tipo':'CONV','informes':[{'mes':'Dic','campo':'03–10/12','muestra':'n CABA no informado (7.936 nacionales)','carga':'Gestión nacional, bolsillo, crisis, presidencial 2027','estado':'Apertura territorial','serie':'Sin serie CABA previa; no encuesta independiente.'}]})
    if not any(c['consultora']=='Survei Consultores' for c in j['cobertura']):
        j['cobertura'].append({'consultora':'Survei Consultores','tipo':'CONV','informes':[{'mes':'Nov','campo':'13–18/11','muestra':'440 · margen, universo y técnica no informados','carga':'Jefatura 2027: candidatos y espacios (dos escenarios, fuente secundaria)','estado':'Parcial','serie':'Medición puntual; original sin localizar.'}]})
    if historical is None:
        p.write_text(json.dumps(j,ensure_ascii=False,indent=2)+'\n')
    print('CABA: 12 pares de categorías de imagen puntual; 8 outsiders, Aresco 2 categorías; Explanans CABA 39 observaciones en 8 bloques; Survei: 17 observaciones en 2 escenarios.')
    return j
if __name__=='__main__':build()
