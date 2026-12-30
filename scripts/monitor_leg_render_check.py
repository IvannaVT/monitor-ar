"""Chequeo visual de Monitor LEG antes de publicar (solo lectura).

Abre monitor_leg.html en Chrome/Chromium y comprueba, en 320, 390, 640, 768 y 1280 px y en ambos temas:
sin desborde horizontal, paneles (agenda, rondas, planteos, Línea F), filtros de la tabla de planteos,
cambio de tema y errores de JavaScript.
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
PANELES = ['agenda', 'rondas', 'planteos', 'linea-f']
FILTROS = ['bloque', 'tema', 'origen']


def revisar(navegador, ancho, tema, errores, capturas=None):
    pagina = navegador.new_page(viewport={'width': ancho, 'height': 900})
    fallas = []
    pagina.on('pageerror', lambda e: fallas.append(str(e)))
    pagina.add_init_script(f"localStorage.setItem('mar-theme','{tema}')")
    pagina.goto((ROOT / 'monitor_leg.html').as_uri())

    def desborda():
        return pagina.evaluate('document.documentElement.scrollWidth > document.documentElement.clientWidth')

    if desborda():
        errores.append(f'{ancho}px {tema}: desborde horizontal')
    for panel in PANELES:
        pagina.evaluate(f"abrirPanel('{panel}')")
        if not pagina.evaluate(f"document.getElementById('{panel}').open"):
            errores.append(f'{ancho}px {tema}: el panel {panel} no abre')
        if panel == 'planteos':
            total = pagina.locator('#tabla-bloques tbody tr').count()
            for filtro in FILTROS:
                selector = pagina.locator(f'select[data-filtro="{filtro}"]')
                for valor in selector.locator('option').all_inner_texts()[1:]:
                    selector.select_option(valor)
                    visibles = pagina.locator('#tabla-bloques tbody tr:visible').count()
                    esperadas = pagina.evaluate("""([f, v]) => [...document.querySelectorAll('#tabla-bloques tbody tr')]
                        .filter(r => r.dataset[f].split('|').includes(v)).length""", [filtro, valor])
                    if visibles != esperadas:
                        errores.append(f'{ancho}px {tema}: filtro {filtro}={valor} muestra {visibles}, esperadas {esperadas}')
                selector.select_option('')
            if pagina.locator('#tabla-bloques tbody tr:visible').count() != total:
                errores.append(f'{ancho}px {tema}: «Todos» no restituye las {total} filas')
        pagina.evaluate(f"cerrarPanel('{panel}')")
    if capturas:
        pagina.screenshot(path=str(capturas / f'leg_{ancho}_{tema}.png'), full_page=True)
    fondo = "getComputedStyle(document.body).backgroundColor"
    antes = pagina.evaluate(fondo)
    pagina.locator('.theme-btn').click()
    pagina.wait_for_timeout(400)
    if pagina.evaluate(fondo) == antes:
        errores.append(f'{ancho}px {tema}: el botón de tema no cambia el fondo')
    if fallas:
        errores.append(f'{ancho}px {tema}: errores de JavaScript {fallas}')
    pagina.close()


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
        capturas = Path(args.capturas) if args.capturas else None
        if capturas:
            capturas.mkdir(parents=True, exist_ok=True)
        for tema in ('dark', 'light'):
            for ancho in ANCHOS:
                revisar(nav, ancho, tema, errores, capturas)
        nav.close()
    if errores:
        print('\n'.join(errores))
        sys.exit(1)
    print(f'Render OK: {len(ANCHOS)} anchos x 2 temas, sin desborde, filtros, paneles y tema operativos.')


if __name__ == '__main__':
    main()
