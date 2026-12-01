"""Chequeo visual de Monitor LEG antes de publicar (solo lectura).

Abre monitor_leg.html en Chrome/Chromium y comprueba, en 320, 390, 640, 768 y 1280 px y en ambos temas:
sin desborde horizontal, filtros por bloque, paneles Agenda/Rondas y numeración C-NN en una sola línea.
Con --capturas DIR guarda capturas de página completa para revisarlas a ojo.

Uso: python scripts/monitor_leg_render_check.py [--capturas DIR] [--chrome RUTA]
Requiere: pip install playwright (y un Chrome/Chromium instalado).
"""
import argparse
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
ANCHOS = [320, 390, 640, 768, 1280]
FILTROS = ['LLA', 'FxBA', 'CD', 'FIT']


def revisar(pagina, ancho, tema, errores):
    pagina.set_viewport_size({'width': ancho, 'height': 900})
    pagina.add_init_script(f"localStorage.setItem('monitor-leg-theme','{tema}')")
    pagina.goto((ROOT / 'monitor_leg.html').as_uri())
    if pagina.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth'):
        errores.append(f'{ancho}px {tema}: desborde horizontal')
    cortados = pagina.evaluate("""() => [...document.querySelectorAll('.cont-num')]
        .filter(n => n.getBoundingClientRect().height > parseFloat(getComputedStyle(n).lineHeight) * 1.6)
        .map(n => n.textContent)""")
    if cortados:
        errores.append(f'{ancho}px {tema}: numeración cortada en {cortados}')
    if pagina.evaluate("document.getElementById('posiciones-detalle').open"):
        errores.append(f'{ancho}px {tema}: «Posiciones por bloque» debe iniciar plegada')
    pagina.evaluate("location.hash='#posiciones'")
    if not pagina.evaluate("document.getElementById('posiciones-detalle').open"):
        errores.append(f'{ancho}px {tema}: el enlace #posiciones no abre «Posiciones por bloque»')
    total = pagina.locator('#tabla-bloques tbody tr').count()
    for filtro in FILTROS:
        pagina.locator(f'.filtros button[onclick*="\'{filtro}\'"]').click()
        visibles = pagina.locator('#tabla-bloques tbody tr:visible').count()
        esperadas = pagina.locator(f'#tabla-bloques tbody tr[data-bloque="{filtro}"]').count()
        if visibles != esperadas:
            errores.append(f'{ancho}px {tema}: filtro {filtro} muestra {visibles}, esperadas {esperadas}')
    pagina.locator('.filtros button[onclick*="\'todos\'"]').click()
    if pagina.locator('#tabla-bloques tbody tr:visible').count() != total:
        errores.append(f'{ancho}px {tema}: «Todos» no restituye las {total} filas')
    for panel in ('agenda', 'rondas'):
        pagina.evaluate(f"abrirPanel('{panel}')")
        if not pagina.evaluate(f"document.getElementById('{panel}').open"):
            errores.append(f'{ancho}px {tema}: el panel {panel} no abre')
        pagina.evaluate(f"cerrarPanel('{panel}')")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--capturas')
    ap.add_argument('--chrome', default=None)
    args = ap.parse_args()
    errores = []
    with sync_playwright() as p:
        opciones = {'args': ['--no-sandbox']}
        if args.chrome:
            opciones['executable_path'] = args.chrome
        nav = p.chromium.launch(**opciones)
        pagina = nav.new_page()
        for tema in ('dark', 'light'):
            for ancho in ANCHOS:
                revisar(pagina, ancho, tema, errores)
                if args.capturas and tema == 'dark':
                    Path(args.capturas).mkdir(parents=True, exist_ok=True)
                    pagina.screenshot(path=str(Path(args.capturas) / f'leg_{ancho}.png'), full_page=True)
        nav.close()
    if errores:
        print('\n'.join(errores))
        sys.exit(1)
    print(f'Render OK: {len(ANCHOS)} anchos x 2 temas, sin desborde, filtros y paneles operativos.')


if __name__ == '__main__':
    main()
