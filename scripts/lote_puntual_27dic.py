"""Lecturas puntuales del cierre Claude 27/12; no habilita series ni pares."""
import csv
import math
from collections import Counter

def construir(cfg, bases, estado, identidades, etiqueta_mes, num):
    def leer(nombre):
        with (bases/nombre).open(encoding='utf-8', newline='') as f:
            return list(csv.DictReader(f,delimiter='\t'))
    fichas = {r['file_id']: r for r in leer(cfg['fichas'])}
    registros = {r['fila']:r for r in estado.anotar(leer(cfg['extracto']))}
    ident = {r['fila']:r for r in identidades}
    if set(registros) != {str(i) for i in range(3003,3134)} or len(fichas)!=6:
        raise ValueError('Lote 27/12: cobertura incompleta')
    conteo=Counter(r['id_informe'] for r in registros.values())
    if conteo != {'CBGLOBALDATA_2026_12_GBA':24,'DALESSIOIROLBERENSZTEIN_2026_11_NAC':4,
                  'ZENTRIX_2026_11_NAC':84,'DOXADATA_2026_12_SFE':13,'SIRI_ORTEGA_2026_12_MDZ':6}:
        raise ValueError('Lote 27/12: cobertura por informe no coincide')
    usados=set(); grupos=[]; traza=[]
    for g in cfg['grupos']:
        items=[]
        for f in map(str,g['filas']):
            if f in usados or f not in registros:
                raise ValueError('Lote 27/12: fila repetida o ausente '+f)
            estado.exigir_publicable(f)
            r=registros[f]; i=ident[f]; ficha=fichas[r['archivo_fuente_file_id']]
            for k in ('id_informe','id_registro','jurisdiccion','universo','id_indicador','categoria_respuesta','dirigente_actor','escenario_electoral','anio','mes','archivo_fuente_file_id'):
                if r[k]!=i[k]: raise ValueError('Lote 27/12: identidad divergente '+f+' '+k)
            if r['mes']!=ficha['mes'] or r['anio']!=ficha['anio'] or ficha['capa_analitica']!='CONV':
                raise ValueError('Lote 27/12: fecha/capa divergente '+f)
            if not r['nivel_comparabilidad'].startswith(('ALTA','MEDIA','BAJA')) or r['unidad']!='%':
                raise ValueError('Lote 27/12: comparabilidad/unidad no reconocida '+f)
            v=num(r['resultado'])
            diferencial=r['id_informe']=='CBGLOBALDATA_2026_12_GBA'
            if not math.isfinite(v) or not (-100 if diferencial else 0)<=v<=100:
                raise ValueError('Lote 27/12: resultado fuera de escala '+f)
            mes=etiqueta_mes(r['mes'],int(r['anio']))
            item={k:r[k] for k in ('id_registro','id_indicador','jurisdiccion','universo','categoria_respuesta','dirigente_actor','escenario_electoral','pregunta_original','nivel_comparabilidad','muestra')}
            item.update(fila=int(f),valor=v,unidad='pp' if diferencial else r['unidad'])
            items.append(item);usados.add(f)
            traza.append(dict(modulo=g['titulo'],ruta='LOTE_27DIC.'+g['tab'],mes=mes,estado='puntual',valor=v,
                base='nivel2_indicadores',fila=int(f),id_informe=r['id_informe'],id_indicador=r['id_indicador'],
                consultora=r['consultora'],categoria=r['categoria_respuesta'],campo=r['fecha_campo_inicio']+'→'+r['fecha_campo_fin'],
                file_id=ficha['file_id'],url_fuente=ficha['link'],nota=g['nota']+' | '+r['nivel_comparabilidad']))
        grupos.append(dict(tab=g['tab'],titulo=g['titulo'],nota=g['nota'],mes=mes,consultora=r['consultora'],
            fuente=ficha['link'],fila_n1=int(ficha['fila']),campo_inicio=ficha['fecha_campo_inicio'],
            campo_fin=ficha['fecha_campo_fin'],muestra=ficha['muestra'],tecnica=ficha['tecnica'],
            fecha_publicacion=ficha['fecha_publicacion'],items=items))
    if usados!=set(registros):raise ValueError('Lote 27/12: registros no representados')
    # CB se trasladó a Provincias el 29/12; se verifica su extracto histórico
    # pero no se emite por segunda vez en el JSON ni en las trazas del Radar.
    traslado = set(range(3003,3027))
    return ([g for g in grupos if not all(i['fila'] in traslado for i in g['items'])],
            [t for t in traza if t['fila'] not in traslado])
