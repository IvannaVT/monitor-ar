"""Controles selectivos del lote 17/12/2026. No certifica los históricos heredados."""
import re
from collections import defaultdict
from normalizar_indicador import cargar as cargar_diccionario, canonico_informe

def periodo_observado(r, diccionario):
    """No confundir la portada con el período de una serie retrospectiva acreditada."""
    ident = canonico_informe(r['id_informe_canonico'], diccionario)
    m = re.search(r'_(20\d{2})_(\d{2})_', ident)
    try:
        mes = int(r['mes'])
    except (ValueError, TypeError):
        mes = 0
    if not m or not 1 <= mes <= 12:
        raise ValueError(f"fila {r['fila']}: periodo nominal incoherente")
    if mes != int(m.group(2)):
        doc = diccionario.get('documentos_retrospectivos_acreditados', {}).get(ident, {})
        period = f'{m.group(1)}-{mes:02}'
        if not (doc.get('archivo_fuente_file_id') and doc.get('evidencia')
                and r.get('archivo_fuente_file_id') == doc['archivo_fuente_file_id']
                and period in doc.get('indicadores', {}).get(r.get('id_indicador'), [])):
            raise ValueError(f"fila {r['fila']}: periodo nominal incoherente")
    return mes


def validar(cfg, n2, registros):
    """Garantiza trazabilidad y admisión explícita; los IDs maestros permanecen intactos."""
    contrato=cfg['lote_opinion']
    diccionario=cargar_diccionario()
    audit={str(r['fila']):r for r in registros}
    if len(audit)!=len(registros):
        raise ValueError('filas de auditoría duplicadas')
    dup={str(k):str(v) for k,v in contrato['duplicados'].items()}
    bloqueadas=set(map(str,contrato['bloqueo_series']))
    pares_bloq=set(map(str,contrato['bloqueo_pares']))
    for d,p in dup.items():
        if d not in n2 or n2[d]['estado_fila']=='ok' or p not in n2:
            raise ValueError(f'duplicado {d} sin marcar o principal {p} ausente')
        if n2[p]['estado_fila']!='ok' or n2[p]['mes']!=n2[d]['mes']:
            raise ValueError(f'Duplicado {d}: ola principal inválida')
        if float(n2[d]['resultado'].replace(',','.'))!=float(n2[p]['resultado'].replace(',','.')):
            raise ValueError(f'Duplicado {d}: cifras distintas de principal {p}')
        if d not in pares_bloq:
            raise ValueError(f'Duplicado {d} no excluido de pares')
    a_por_ruta=defaultdict(set)
    for a in cfg['asignaciones']:
        if 'fila' not in a:
            continue
        f=str(a['fila'])
        if f in bloqueadas:
            raise ValueError(f'fila {f} bloqueada para series')
        a_por_ruta[a['ruta']].add(f)
        if f in audit and audit[f]['fuente']=='secundaria' and f in {str(x) for s in contrato['series'] for x in s['filas']}:
            r=audit[f]
            if r['comparabilidad']!='MEDIA' or not r['url'].startswith('https://') or not a.get('rotulo','').startswith('FUENTE SECUNDARIA · '):
                raise ValueError(f'fila {f}: secundaria sin trazabilidad o evidencia MEDIA')
    def mes(r):
        return periodo_observado(r, diccionario)
    for s in contrato['series']:
        fids=list(map(str,s['filas']))
        if len(fids)<3 or len(fids)!=len(set(fids)):
            raise ValueError(f"{s['ruta']}: mínimo tres olas distintas")
        seq=[audit[f] for f in fids]
        meses=[mes(r) for r in seq]
        if any(b-a!=1 for a,b in zip(meses,meses[1:])):
            raise ValueError(f"{s['ruta']}: olas no consecutivas")
        if not set(fids)<=a_por_ruta[s['ruta']]:
            raise ValueError(f"{s['ruta']}: falta una ola en mapping")
        ids=set()
        for f,r in zip(fids,seq):
            if r['estado']!='elegible' or f in bloqueadas:
                raise ValueError(f'{f}: revisión metodológica no habilitada')
            if f not in n2 or n2[f]['estado_fila']!='ok' or n2[f]['id_informe']!=r['id_informe']:
                raise ValueError(f'{f}: extracto ausente o divergente')
            if float(n2[f]['resultado'].replace(',','.'))!=float(r['resultado'].replace(',','.')):
                raise ValueError(f'{f}: resultado divergente del extracto')
            i=canonico_informe(r['id_informe_canonico'],diccionario)
            identidad_ola = (i, mes(r)) if i in diccionario.get('documentos_retrospectivos_acreditados', {}) else i
            if identidad_ola in ids or not r['url'].startswith('https://'):
                raise ValueError(f'{f}: identidad de ola o fuente inválida')
            ids.add(identidad_ola)
            u=r['universo'].lower()
            sin_univ=not u.strip() or any(x in u for x in ('pendiente','no informado'))
            if sin_univ:
                exc=contrato['excepciones']
                permitida=(i.startswith('UDESAESPOP_2026_11_') and 'ESPOP_nov' in exc) or (i.startswith('ISASIBURDMAN_2026_09_') and 'Isasi_sep' in exc) or (i.startswith('GIACOBBE_') and 'Giacobbe' in exc)
                if not permitida:
                    raise ValueError(f'{f}: universo no acreditado y sin excepción específica')
                if f not in pares_bloq and not i.startswith('GIACOBBE_'):
                    raise ValueError(f'{f}: excepción longitudinal no habilita pares')
    # Otros cortes históricos pueden permanecer en tablas descriptivas, no como encadenamiento.
    for grupo in cfg['evolucion']:
        for f in grupo['filas']:
            nums=[str(x.get('fila','')) for x in f['celdas']]
            if set(nums)&set(dup):raise ValueError('duplicado en evolución')
            if set(nums)&{str(i) for i in range(2421,2439)} and len(nums)!=1:
                raise ValueError('DC: escala de noviembre no comparable con otras olas')
    return audit
