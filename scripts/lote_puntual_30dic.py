"""Corte N2 29/12/2026: lecturas puntuales, sin N1 ni elegibilidad longitudinal."""
import csv
import math
import re
import unicodedata

EXTRACTO = 'nivel2_lote_2026-12-30.tsv'
RANGOS = {
    'ANALOGIAS_2026_12_NAC': (3270, 3286),
    'DCCONSULTORES_2026_12_NAC': (3287, 3312),
    'HAIME_2026_12_NAC': (3256, 3257),
    'ISASIBURDMAN_2026_12_NAC': (3261, 3263),
    'OPSA_2026_12_NAC': (3264, 3269),
    'CBGLOBALDATA_2026_12_NAC': (3258, 3260),
    'DCCONSULTORES_2026_12_CABA': (3313, 3405),
    'SENTIMIENTOSPUBLICOS_2026_12_NAC': (2922, 2989),
    'QSOCIAL_2026_12_NAC_FIESTAS': (2892, 2921),
    'DELFOS_2026_12_NAC_PAPA': (2686, 2701),
    'ENTER_2026_12_SL_ROSEMBLAT': (3138, 3141),
    'SUSTANTIVA_2026_12_SL_GELATINA': (3134, 3137),
    'CIF_2026_11_NAC_INDICELIDER': (3142, 3145),
    # Incorporadas por decisión de Ivanna (30/12): sin ficha técnica; fecha por publicación.
    'QSOCIAL_2026_12_NAC_BALANCE': (2612, 2614),
    'LASASTRERIA_2026_12_NAC': (2623, 2644),
}
SECUNDARIAS = {'HAIME_2026_12_NAC', 'ISASIBURDMAN_2026_12_NAC',
               'OPSA_2026_12_NAC', 'CBGLOBALDATA_2026_12_NAC', 'DCCONSULTORES_2026_12_CABA'}


def canon(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().upper()


def destino(r):
    informe, tema = r['id_informe'], canon(r['tema'])
    if informe == 'CIF_2026_11_NAC_INDICELIDER':
        return 'indicadores-tem', 'Indicador anticipado de actividad económica', 'TEM'
    if informe in ('ENTER_2026_12_SL_ROSEMBLAT', 'SUSTANTIVA_2026_12_SL_GELATINA'):
        return 'sl', 'Conversación digital', 'SL'
    if tema.startswith(('POLITICA Y ELECCIONES', 'VOTO')):
        return ('territorio' if r['jurisdiccion']=='CABA' else 'voto'), 'Escenarios electorales', 'CONV'
    if tema.startswith('IMAGEN'):
        return 'imagen', 'Imagen de dirigentes', 'CONV'
    if tema.startswith('GESTION'):
        return 'imagen', 'Gestión nacional', 'CONV'
    if tema in ('ECONOMIA', 'CONSUMO'):
        return 'indicadores', 'Bolsillo y situación económica', 'CONV'
    if tema == 'CLIMA SOCIAL':
        return 'semaforo', 'Clima social', 'CONV'
    if tema in ('AGENDA PUBLICA', 'TEMATICA ESPECIAL'):
        return 'agenda', 'Agenda pública' if tema=='AGENDA PUBLICA' else 'Temática especial', 'CONV'
    raise ValueError('Tema no asignado: '+tema)


def construir(bases, estado, identidades, etiqueta_mes, num):
    with (bases / EXTRACTO).open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    esperadas = {str(i): k for k, (a,b) in RANGOS.items() for i in range(a,b+1)}
    if len(rows) != len(esperadas) or {r['fila']: r['id_informe'] for r in rows} != esperadas:
        raise ValueError('Lote 30/12: cobertura de filas/informes incorrecta')
    grupos = {}
    traza = []
    keys = ('id_registro','id_informe','id_indicador','jurisdiccion','universo',
            'categoria_respuesta','dirigente_actor','escenario_electoral','anio','mes','archivo_fuente_file_id')
    for r in rows:
        f, informe = r['fila'], r['id_informe']
        estado.exigir_publicable(f)
        if r['estado_fila'] != 'ok' or any(r[k] != identidades[f][k] for k in keys):
            raise ValueError('Lote 30/12: identidad divergente '+f)
        tab, dimension, capa = destino(r)
        if r['jurisdiccion'] not in ('CABA','Nacional') or (tab=='voto' and r['jurisdiccion']!='Nacional'):
            raise ValueError('Lote 30/12: jurisdicción divergente '+f)
        mes = etiqueta_mes(r['mes'], int(r['anio']))
        if mes != ('Nov-26' if capa=='TEM' else 'Dic-26'):
            raise ValueError('Lote 30/12: mes no acreditado '+f)
        v = num(r['resultado'])
        u = r['unidad']
        if not math.isfinite(v) or (u=='%' and not 0<=v<=100) or (u not in ('%', '% (variacion mensual)', '% (variacion interanual)', 'personas', 'menciones', 'puntos')):
            raise ValueError('Lote 30/12: unidad o escala no reconocida '+f)
        secundaria = informe in SECUNDARIAS
        if secundaria:
            fuentes = [x.rstrip('.,;)') for x in re.findall(r'https://[^\s·]+', r['observaciones'])]
            if not fuentes or not r['observaciones'].startswith('FUENTE SECUNDARIA'):
                raise ValueError('Lote 30/12: secundaria sin URL '+f)
        else:
            ident = r['archivo_fuente_file_id']
            if not re.fullmatch(r'[\w-]+', ident):
                raise ValueError('Lote 30/12: primaria sin archivo '+f)
            fuentes = ['https://drive.google.com/file/d/'+ident+'/view']
        item = {k:r[k] for k in (*keys, 'tema','subtema','pregunta_original',
                                'nivel_comparabilidad','muestra','tecnica','observaciones')}
        item.update(fila=int(f), valor=v, unidad=u, valor_literal=r['resultado'], fuentes=fuentes,
                    secundaria=secundaria, proyeccion=int(f) in (2700,2701))
        # Preguntas no publicadas se mantienen separadas por escenario/indicador cuando
        # el mismo informe tiene más de un instrumento. No se crean equivalencias de IDs.
        pregunta = r['pregunta_original']
        clave_pregunta = (pregunta, r['subtema'], r['escenario_electoral'])
        if informe=='OPSA_2026_12_NAC' and tab=='voto':
            clave_pregunta += (r['id_indicador'],)
        if informe=='DCCONSULTORES_2026_12_CABA' and tab=='territorio':
            clave_pregunta += (r['id_indicador'],)
        if informe=='LASASTRERIA_2026_12_NAC' and tab=='voto':
            clave_pregunta += (r['dirigente_actor'],)
        if dimension=='Imagen de dirigentes':
            clave_pregunta += (r['dirigente_actor'],)
        key = (informe, tab, dimension)
        g = grupos.setdefault(key, dict(id_informe=informe, tab=tab, dimension=dimension, capa=capa,
            consultora=r['consultora'], titulo=r['informe_titulo'], mes=mes, jurisdiccion=r['jurisdiccion'],
            secundaria=secundaria, preguntas={}))
        p = g['preguntas'].setdefault(clave_pregunta, dict(pregunta=pregunta, subtema=r['subtema'],
            escenario=r['escenario_electoral'], actor=r['dirigente_actor'] if dimension=='Imagen de dirigentes' or informe=='LASASTRERIA_2026_12_NAC' else '', items=[]))
        p['items'].append(item)
        traza.append(dict(modulo=dimension,ruta='LOTE_30DIC.'+tab,mes=mes,estado='puntual',valor=v,
            base='nivel2_indicadores',fila=int(f),id_informe=informe,id_indicador=r['id_indicador'],
            consultora=r['consultora'],categoria=r['categoria_respuesta'],campo=r['fecha_campo_inicio']+'→'+r['fecha_campo_fin'],
            file_id=r['archivo_fuente_file_id'],url_fuente=fuentes[0],nota=r['observaciones']+' | '+r['nivel_comparabilidad'],
            secundaria='FUENTE SECUNDARIA · '+fuentes[0] if secundaria else ''))
    for g in grupos.values():
        g['preguntas'] = list(g['preguntas'].values())
    return list(grupos.values()), traza
