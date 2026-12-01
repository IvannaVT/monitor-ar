"""Resumen de cambios de data/legislativo.json para la PR semanal de Monitor LEG (solo lectura).

Compara el JSON de trabajo con una referencia git (por defecto HEAD) y lista, por sección, los registros
agregados, retirados y modificados (con los campos que cambiaron). También informa si el corte avanzó,
cuántos registros llevan fuentes consultadas después del corte y las huellas vigentes:
`contenido_sha256` calculada sobre el contenido actual y la registrada en `revision`.

No escribe ningún archivo ni modifica `revision`: la aprobación y el responsable los registra la persona
que hizo el cotejo editorial (ver docs/ACTUALIZACION-SEMANAL.md).

Uso: python scripts/monitor_leg_cambios.py [--ref HEAD]
"""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUTA = 'data/legislativo.json'
SECCIONES = ['rondas', 'preguntas', 'temas', 'declaraciones', 'seguimiento', 'agenda', 'bloques',
             'preguntas_bloques', 'panorama', 'novedades', 'controversias']


def huella(d):
    contenido = {k: v for k, v in d.items() if k != 'revision'}
    texto = json.dumps(contenido, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(texto.encode()).hexdigest()


def cargar_ref(ref):
    salida = subprocess.run(['git', 'show', f'{ref}:{RUTA}'], cwd=ROOT, capture_output=True, check=True)
    return json.loads(salida.stdout.decode('utf-8'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ref', default='HEAD')
    ref = ap.parse_args().ref
    ahora = json.loads((ROOT / RUTA).read_text(encoding='utf-8'))
    antes = cargar_ref(ref)

    print(f'Corte: {antes["corte"]} ({ref}) -> {ahora["corte"]} (trabajo)')
    if ahora['corte'] == antes['corte']:
        print('  El corte no cambió.')
    cambios = 0
    for sec in SECCIONES:
        a = {r['id']: r for r in antes.get(sec, [])}
        n = {r['id']: r for r in ahora.get(sec, [])}
        lineas = [f'  + {i}: alta' for i in n if i not in a]
        lineas += [f'  - {i}: retirado' for i in a if i not in n]
        for i in n:
            if i in a and a[i] != n[i]:
                campos = [c for c in sorted(set(a[i]) | set(n[i])) if a[i].get(c) != n[i].get(c)]
                lineas.append(f'  ~ {i}: modificado ({", ".join(campos)})')
        if lineas:
            print(f'[{sec}]')
            print('\n'.join(lineas))
            cambios += len(lineas)
    nuevas = [k for k in ahora['fuentes'] if k not in antes['fuentes']]
    if nuevas:
        print(f'[fuentes] altas: {", ".join(nuevas)}')
        cambios += len(nuevas)
    if not cambios:
        print('Sin cambios de contenido respecto de la referencia.')

    tardias = [k for k, s in ahora['fuentes'].items() if s['consultada'] > ahora['corte']]
    if tardias:
        print(f'ATENCIÓN: fuentes consultadas después del corte: {", ".join(tardias)}')
    calculada = huella(ahora)
    registrada = ahora['revision']['contenido_sha256']
    print(f'contenido_sha256 calculada: {calculada}')
    print('Coincide con la registrada en revision.' if calculada == registrada else
          'NO coincide con la registrada: el contenido cambió después de la última revisión. '
          'Tras el cotejo, el responsable registra la nueva huella en revision.')


if __name__ == '__main__':
    main()
