"""Construye la serie especial QMonitor desde filas N2, nunca desde valores precargados."""
from __future__ import annotations

MESES = ('Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic')


def construir_qmonitor(spec, fila_publicable, identidades):
    primeras = {}
    referencias = {'pos': [], 'neg': []}
    notas = []
    for grupo in spec['grupos']:
        secundaria = grupo['fuente'] == 'secundaria'
        periodo = grupo['periodo']
        familia = grupo['familia']
        if grupo['fuente'] not in ('primaria', 'secundaria') or familia not in ('historico', 'canonica'):
            raise ValueError('QMonitor: fuente o familia de indicador desconocida')
        if periodo not in ('acreditado', 'difusion_reserva', 'excepcion'):
            raise ValueError('QMonitor: estado temporal desconocido')
        if not secundaria and (periodo != 'acreditado' or familia != 'canonica'):
            raise ValueError('QMonitor: fuente primaria con reserva no autorizada')
        if secundaria and (not grupo.get('nota') or not grupo.get('url', '').startswith('https://')):
            raise ValueError('QMonitor: fuente secundaria sin respaldo explícito')
        marca = {'acreditado': '', 'difusion_reserva': '†', 'excepcion': '*'}[periodo]
        for campo in ('pos', 'neg'):
            categoria = {'pos': 'POSITIVA', 'neg': 'NEGATIVA'}[campo]
            for f in grupo[campo]:
                f = str(f)
                r = fila_publicable(f)  # Incluye control AF:AH, incluso posible_duplicado.
                ident = identidades[f]
                if (ident['estado_fila'] != 'ok' or
                        any(r[k] != ident[k] for k in ('id_informe', 'id_indicador', 'mes'))):
                    raise ValueError(f'QMonitor N2 {f}: identidad divergente o no publicable')
                esperado = (f'ECONO_PAIS_EVAL_{categoria}_QMONITOR_NAC' if familia == 'historico'
                            else f'ECONO_SITUACION_PAIS_{categoria}')
                if r['id_indicador'] != esperado:
                    raise ValueError(f'QMonitor N2 {f}: indicador inesperado')
                anio, mes = int(ident['anio']), int(ident['mes'])
                if not 1 <= mes <= 12:
                    raise ValueError(f'QMonitor N2 {f}: periodo inválido')
                k = (anio, mes)
                # La excepción temporal es expresa y está limitada a las dos filas autorizadas.
                if periodo == 'excepcion' and ((anio, mes) != (2026, 1) or f not in ('2325', '2326')):
                    raise ValueError(f'QMonitor N2 {f}: excepción temporal fuera del alcance autorizado')
                if f in ('2325', '2326') and periodo != 'excepcion':
                    raise ValueError('QMonitor: enero 2026 no acredita publicación')
                celda = primeras.setdefault(k, {'secundaria': secundaria, 'periodo': periodo,
                                                 'marca': marca, 'pos': None, 'neg': None})
                if (celda['secundaria'] != secundaria or celda['periodo'] != periodo
                        or celda[campo] is not None):
                    raise ValueError(f'QMonitor: colisión de fuente/categoría en {k}')
                valor = float(r['resultado'].replace(',', '.'))
                celda[campo] = valor
                referencias[campo].append(int(f))
                if secundaria:
                    notas.append({'indicador': f'Evaluación economía del país · {categoria.lower()}',
                                  'mes': f'{MESES[mes-1]}-{anio%100:02}{marca}', 'valor': valor, 'fila': int(f),
                                  'rotulo': f"FUENTE SECUNDARIA · QMonitor · MEDIA · N2 fila {f} · {grupo['nota']} {grupo['url']}" })
    if not primeras:
        raise ValueError('QMonitor: faltan observaciones')
    a, m = min(primeras)
    ultimo = max(primeras)
    serie = {'meses': [], 'pos': [], 'neg': [], 'estado_periodo': [], 'fuente_periodo': [],
             'fuente': spec['fuente'], 'rotulo': spec['nota']}
    while (a, m) <= ultimo:
        dato = primeras.get((a,m), {})
        serie['meses'].append(f'{MESES[m-1]}-{a%100:02}' + dato.get('marca', ''))
        serie['estado_periodo'].append(dato.get('periodo', 'sin_dato'))
        serie['fuente_periodo'].append(('secundaria' if dato['secundaria'] else 'primaria') if dato else None)
        if dato and any(dato[c] is None for c in ('pos', 'neg')):
            raise ValueError(f'QMonitor: par de categorías incompleto en {(a,m)}')
        for campo in ('pos','neg'):
            serie[campo].append(dato.get(campo))
        a, m = (a+1, 1) if m == 12 else (a, m+1)
    pregunta = {'modulo': 'Economía del país · evaluación', 'tab': 'indicadores',
                'titulo': 'Evaluación de la economía del país · QMonitor',
                'nota': spec['nota'], 'filas': [
                    {'consultora': 'QMonitor', 'etiqueta': f'QMonitor · evaluación economía {cat}', 'filas': referencias[c]}
                    for c, cat in [('pos','positiva'), ('neg','negativa')]]}
    return {'serie': serie, 'pregunta': pregunta, 'notas': notas}
