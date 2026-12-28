"""Corte oficial UTDT: serie total y lecturas puntuales, sin reescribir N2."""
import json
import re

EXTRACTO = 'icg_lote_2026-12-28.json'
TOTAL = 'ICG_DITELLA_TOTAL'
COMPONENTES = ['ICG_DITELLA_HONESTIDAD', 'ICG_DITELLA_CAPACIDAD', 'ICG_DITELLA_EFICIENCIA', 'ICG_DITELLA_EVAL_GOBIERNO', 'ICG_DITELLA_INTERES_GENERAL']


def variacion(texto):
    """Lee el porcentaje literalmente informado; jamás lo calcula a partir del índice."""
    m = re.match(r'^(Sube )?([+\-−]?\d+(?:[,.]\d+)?)%', texto)
    if not m or not (m.group(1) or m.group(2).startswith(('+', '-', '−'))):
        raise ValueError('ICG: variación oficial no reconocida ' + texto)
    return float(m.group(2).replace('−', '-').replace(',', '.'))


def construir(path, estado, identidades, serie, eje, var_cfg, num):
    data = json.loads(path.read_text(encoding='utf-8'))
    rows = {r['fila']: r for r in data['n2']}
    if len(rows) != 11 or set(rows) != {1086, 1788, *range(3163, 3172)}:
        raise ValueError('ICG: extracto fuera de alcance')
    fichas = {r['fila']: r for r in data['n1']}
    ficha = fichas[534]
    if int(ficha['n_indicadores_n2']) != 9 or int(fichas[389]['n_indicadores_n2']) != 1:
        raise ValueError('ICG: cobertura N1 no conciliada')
    keys = ['id_informe', 'id_indicador', 'categoria_respuesta', 'dirigente_actor', 'escenario_electoral', 'jurisdiccion', 'universo', 'anio', 'mes', 'archivo_fuente_file_id', 'estado_fila', 'id_registro', 'duplicado_de']
    for fila, r in rows.items():
        estado.exigir_publicable(fila)
        i = identidades[str(fila)]
        if any(str(r[k]) != i[k] for k in keys) or r['unidad'] != 'puntos (0-5)' or not 0 <= num(r['resultado']) <= 5:
            raise ValueError(f'ICG: identidad o escala divergente {fila}')
    diciembre = [rows[f] for f in range(3163, 3172)]
    if any(r['archivo_fuente_file_id'] != ficha['file_id'] or r['id_informe'] != 'ICG_DITELLA_2026_12_NAC' or r['anio'] != ficha['anio'] or r['mes'] != ficha['mes'] or r['fecha_campo_inicio'] != ficha['fecha_campo_inicio'] or r['fecha_campo_fin'] != ficha['fecha_campo_fin'] for r in diciembre) or ficha['capa_analitica'] != 'CONV':
        raise ValueError('ICG: ficha diciembre no conciliada')
    if rows[1788]['archivo_fuente_file_id'] != fichas[389]['file_id']:
        raise ValueError('ICG: ficha noviembre no conciliada')
    total = rows[3163]
    serie_corta = []
    for fila, mes, etiqueta in [(1086, '10', 'Oct-26'), (1788, '11', 'Nov-26'), (3163, '12', 'Dic-26')]:
        r = rows[fila]
        if r['id_indicador'] != TOTAL or r['categoria_respuesta'] != 'Índice total' or r['jurisdiccion'] != 'Nacional' or r['nivel_comparabilidad'] != 'ALTA' or r['mes'] != mes or r['anio'] != '2026' or any(r[k] != total[k] for k in ('consultora', 'universo', 'tecnica', 'muestra', 'pregunta_original', 'unidad')) or serie[eje.index(etiqueta)] != num(r['resultado']):
            raise ValueError(f'ICG: ola nacional no equivalente {fila}')
        serie_corta.append({'mes': etiqueta, 'valor': num(r['resultado']), 'fila': fila, 'id_registro': r['id_registro'], 'file_id': r['archivo_fuente_file_id']})
    vm, va = variacion(total['variacion_mensual']), variacion(total['variacion_anual'])
    if var_cfg['mes'] != 'Dic-26' or var_cfg['valor'] != vm:
        raise ValueError('ICG: variación oficial divergente')
    componentes, cortes, trazas = [], [], []
    for fila in range(3164, 3172):
        r = rows[fila]
        es_corte = fila >= 3169
        if es_corte:
            zona = ['CABA', 'GBA', 'Interior'][fila - 3169]
            if r['id_indicador'] != TOTAL or r['jurisdiccion'] != zona or r['categoria_respuesta'] != 'Índice total - corte ' + zona or not r['nivel_comparabilidad'].startswith('MEDIA'):
                raise ValueError('ICG: corte geográfico inesperado ' + str(fila))
        elif r['id_indicador'] != COMPONENTES[fila - 3164] or r['jurisdiccion'] != 'Nacional' or r['nivel_comparabilidad'] != 'ALTA':
            raise ValueError('ICG: componente inesperado ' + str(fila))
        item = {'fila': fila, 'id_registro': r['id_registro'], 'id_indicador': r['id_indicador'], 'etiqueta': zona if es_corte else r['categoria_respuesta'], 'valor': num(r['resultado']), 'variacion_mensual_informada': variacion(r['variacion_mensual']), 'comparabilidad': 'MEDIA' if es_corte else 'ALTA'}
        (cortes if es_corte else componentes).append(item)
        trazas.append({'modulo': 'ICG · medición puntual', 'ruta': 'ICG_DIC.' + ('cortes_zonales' if es_corte else 'componentes'), 'mes': 'Dic-26', 'estado': 'puntual', 'valor': item['valor'], 'base': 'nivel2_indicadores', 'fila': fila, 'id_informe': r['id_informe'], 'id_indicador': r['id_indicador'], 'consultora': r['consultora'], 'categoria': r['categoria_respuesta'], 'campo': r['fecha_campo_inicio'] + '→' + r['fecha_campo_fin'], 'file_id': ficha['file_id'], 'url_fuente': ficha['link'], 'nota': r['nivel_comparabilidad'] + ' · variación mensual según informe: ' + r['variacion_mensual']})
    return {'id_informe': total['id_informe'], 'rotulo': 'ICG · UTDT · Poliarquía · dic-26 · n=1.000 · telefónica', 'mes': 'Dic-26', 'fila_n1': 534, 'n_indicadores_n2': 9, 'serie_total': serie_corta, 'variacion_mensual_informada': vm, 'variacion_anual_informada': va, 'componentes': componentes, 'cortes_zonales': cortes, 'fuente': ficha['link'], 'universo': ficha['universo'], 'muestra': ficha['muestra'], 'tecnica': ficha['tecnica'], 'tipo_muestra': ficha['tipo_muestra'], 'cobertura': ficha['cobertura_territorial'], 'campo_inicio': ficha['fecha_campo_inicio'], 'campo_fin': ficha['fecha_campo_fin'], 'fecha_publicacion': ficha['fecha_publicacion'], 'margen_error': ficha['margen_error'], 'nivel_confianza': ficha['nivel_confianza']}, trazas
