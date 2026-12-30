#!/usr/bin/env python3
"""Control de vigencias: qué contenido publicado quedó fuera de plazo.

Los períodos de datos se leen de los archivos que publica el sitio; la revisión
PASO y el umbral fiscal se registran en la configuración. Solo avisa; nunca hace fallar la publicación por
un dato vencido ni modifica datos.
"""
import argparse, calendar, datetime as dt, json, math
from pathlib import Path
from zoneinfo import ZoneInfo

RAIZ = Path(__file__).resolve().parents[1]
MESES = 'ene feb mar abr may jun jul ago sep oct nov dic'.split()

def mes(texto):
    """'Nov-26' -> (2026, 11)."""
    m, a = texto.lower().split('-')
    return 2000 + int(a), MESES.index(m[:3]) + 1

def sumar(periodo, n):
    a, m = divmod(periodo[0] * 12 + periodo[1] - 1 + n, 12)
    return a, m + 1

def fin_de_mes(p):
    return dt.date(p[0], p[1], calendar.monthrange(*p)[1])

def etiqueta(p):
    return f'{MESES[p[1] - 1]}-{p[0] % 100:02d}'

def ultimo_fiscal(filas):
    # Una fecha sin ambos resultados informados no acredita un nuevo período.
    return max(dt.date.fromisoformat(r[0]) for r in filas if all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in r[1:3]))


def items(radar, api, config):
    enc = {x['serie']: mes(x['periodo']) for x in radar['ENCABEZADO']['publicados']}
    def proxima(serie, desfase, dia):
        a, m = sumar(enc[serie], desfase)
        return dt.date(a, m, dia)
    out = []
    def add(id_, titulo, ultimo, vence, regla):
        out.append({'id': id_, 'titulo': titulo, 'ultimo': ultimo, 'vence': vence.isoformat(), 'regla': regla})
    # Indicadores: vence cuando ya debió publicarse el período siguiente.
    add('ipc', 'IPC Nacional', etiqueta(enc['IPC']), proxima('IPC', 2, 18), 'mes siguiente, publicado hacia el 18')
    add('ipcba', 'IPCBA CABA', etiqueta(enc['IPCBA_FULL']), proxima('IPCBA_FULL', 2, 15), 'mes siguiente, publicado hacia el 15')
    add('icc', 'ICC UTDT', etiqueta(enc['ICC']), proxima('ICC', 1, 28), 'mes siguiente, publicado antes del 28')
    add('icg', 'ICG UTDT', etiqueta(enc['ICG']), proxima('ICG', 2, 3), 'mes siguiente, publicado antes del 3 posterior')
    fiscal = ultimo_fiscal(api['fiscal'] + [[c['periodo'], c['primario'], c['financiero']] for c in api.get('fiscal_comunicados', [])])
    p = (fiscal.year, fiscal.month)
    plazo = config['fiscal']
    a, m = sumar(p, plazo['meses_desde_ultimo'])
    add('fiscal', 'Resultado fiscal', etiqueta(p), dt.date(a, m, plazo['dia']), f"Día {plazo['dia']} del mes esperado de difusión del siguiente período (umbral operativo)")
    out[-1].update(periodo=fiscal.isoformat(), plazo=plazo)
    olas = [mes(m) for i, m in enumerate(radar['MI']) if any(v['pos'][i] is not None for v in radar['IMG'].values())]
    add('imagen', 'Encuestas de imagen', etiqueta(max(olas)), fin_de_mes(max(olas)) + dt.timedelta(45), '45 días sin ola nueva')
    sl = max(mes(m) for m in radar['ISN_RD_MES'])
    add('isn', 'Conversación digital (ISN mensual)', etiqueta(sl), fin_de_mes(sl) + dt.timedelta(30), '30 días sin mes nuevo')
    paso = config['paso']
    fecha_revision = dt.date.fromisoformat(paso['fecha_revision'])
    fecha_leible = fecha_revision.strftime('%d/%m/%Y')
    reserva = ' · BO no consultado' if not paso['bo_consultado'] else ''
    estado = 'sin constatación oficial' if paso['estado'] == 'sin_constatar' else paso['estado']
    add('paso', 'Estado de las PASO', f'revisión {fecha_leible} · {estado}{reserva}', fecha_revision + dt.timedelta(7), '7 días sin revisión documental')
    out[-1].update(fecha_revision=fecha_revision.isoformat(), estado=paso['estado'], texto_publico=paso['texto_publico'] + ' al ' + fecha_leible + '.')
    return out

def vencidos(lista, hoy):
    return [x for x in lista if x['vence'] < hoy.isoformat()]

def aviso(lista):
    if not lista:
        return ''
    filas = ''.join(f"| {x['titulo']} | {x['ultimo']} | {x['vence']} | {x['regla']} |\n" for x in lista)
    return ('Contenido fuera de plazo según el corte publicado (resultado fiscal: respaldo del sitio). Verificar la fuente antes de cargar; el aviso no confirma que exista un dato nuevo.\n\n'
            '| Contenido | Último disponible | Venció | Regla |\n|---|---|---|---|\n' + filas)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--publicar', help='escribe la lista completa para la página')
    ap.add_argument('--aviso', help='escribe el texto del aviso (vacío si no hay vencidos)')
    ap.add_argument('--sitio', default='_site', help='carpeta generada por build_site.sh')
    ap.add_argument('--hoy', help='AAAA-MM-DD, para pruebas')
    a = ap.parse_args()
    sitio = RAIZ / a.sitio
    lee = lambda f: (sitio / f).read_text(encoding='utf-8')
    lista = items(json.loads(lee('data/radar_data.json')), json.loads(lee('data/indicadores_api.json')), json.loads((RAIZ / 'data/vigencias_config.json').read_text(encoding='utf-8')))
    hoy = dt.date.fromisoformat(a.hoy) if a.hoy else dt.datetime.now(ZoneInfo('America/Argentina/Buenos_Aires')).date()
    fuera = vencidos(lista, hoy)
    if a.publicar:
        Path(a.publicar).write_text(json.dumps(lista, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    if a.aviso:
        Path(a.aviso).write_text(aviso(fuera), encoding='utf-8')
    print(f'vigencias OK: {len(lista)} controlados, {len(fuera)} fuera de plazo' + ''.join(f"\n  - {x['titulo']}: {x['ultimo']}" for x in fuera))

if __name__ == '__main__':
    main()
