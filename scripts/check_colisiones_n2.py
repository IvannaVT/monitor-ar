"""Puerta previa a la generación: colisiones de identidad en el maestro N2.

La clave reproduce el §4 vigente. No deduce identidad por resultado ni elige
principales. El extracto de identidades debe contener toda N2 (incluidos los
duplicados) y reconciliarse con AF:AH, nunca con un subconjunto del Radar.
"""
from __future__ import annotations

import argparse
import csv
import unicodedata
from collections import defaultdict
from pathlib import Path
from estado_n2 import EstadoN2, OK, REGISTRO

IDENTIDADES = Path(__file__).resolve().parent.parent / 'data/bases/nivel2_identidades.tsv'
CLAVE = ('id_informe', 'id_indicador', 'categoria_respuesta', 'dirigente_actor',
         'escenario_electoral', 'jurisdiccion', 'universo', 'anio', 'mes')
REQUERIDAS = {'fila', 'id_registro', 'estado_fila', 'duplicado_de', 'anio', 'mes', 'archivo_fuente_file_id', *CLAVE}


def normalizar(v):
    return ' '.join(unicodedata.normalize('NFC', str(v or '')).upper().split())


def periodo(v):
    # Las celdas 3 y 03 representan el mismo período; vacío sigue vacío.
    valor = normalizar(v)
    return str(int(valor)) if valor.isdigit() else valor


def clave(r):
    return tuple(periodo(r[c]) if c in ('anio', 'mes') else normalizar(r[c]) for c in CLAVE)


def cargar_identidades(path=IDENTIDADES):
    with Path(path).open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f, delimiter='\t')
        faltan = REQUERIDAS - set(reader.fieldnames or [])
        if faltan:
            raise ValueError('Identidades N2 incompletas: faltan ' + ', '.join(sorted(faltan)))
        rows = list(reader)
    if not rows:
        raise ValueError('Identidades N2 vacías')
    EstadoN2(rows)  # identidades únicas, estados y referencias principales válidos
    numeros = sorted(int(r['fila']) for r in rows)
    if numeros != list(range(2, numeros[-1] + 1)):
        raise ValueError('Identidades N2 no cubren todas las filas desde la 2')
    return rows


def colisiones(rows):
    grupos = defaultdict(list)
    for r in rows:
        if r['estado_fila'] == OK:
            grupos[clave(r)].append(r['fila'])
    return sorted((sorted(f, key=int) for f in grupos.values() if len(f) > 1),
                  key=lambda f: int(f[0]))


def exigir_sin_colisiones(path=IDENTIDADES, registro_path=REGISTRO):
    """Falla cerrado antes de escribir JSON. El control también se aplica a --check."""
    rows = cargar_identidades(path)
    if registro_path is not None:
        reg = EstadoN2.cargar(registro_path)
        if set(reg.por_fila) != {r['fila'] for r in rows}:
            raise ValueError('Identidades y AF:AH no tienen la misma cobertura')
        for r in rows:
            if any(r[k] != reg.estado(r['fila'])[k]
                   for k in ('id_registro', 'estado_fila', 'duplicado_de')):
                raise ValueError(f"Identidades y AF:AH divergen en N2 {r['fila']}")
    grupos = colisiones(rows)
    if grupos:
        listado = '; '.join(','.join(f) for f in grupos)
        raise ValueError(f'{len(grupos)} grupos de claves repetidas en estado ok: {listado}. Resolver con evidencia antes de regenerar.')
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('extracto', nargs='?', type=Path, default=IDENTIDADES)
    parser.add_argument('--estado', type=Path, default=None,
                        help='AF:AH del mismo corte; obligatorio en la generación')
    args = parser.parse_args()
    try:
        n = exigir_sin_colisiones(args.extracto, args.estado)
    except (ValueError, OSError) as e:
        parser.exit(1, f'BLOQUEADO: {e}\n')
    print(f'Control N2 aprobado: {n} filas, sin claves repetidas en estado ok')


if __name__ == '__main__':
    main()
