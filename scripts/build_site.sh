#!/usr/bin/env bash
# Construye el sitio público en _site/ después de validar el contenido.
#
# Lo invocan el workflow de GitHub Pages y el build de Netlify, de modo que
# ambas rutas publiquen exactamente los mismos archivos y detrás del mismo
# chequeo previo. PUBLICACION.md establece no usar rutas de publicación que
# omitan el chequeo; mientras las dos pasen por acá, esa condición se cumple
# por configuración y no por disciplina.
#
# Si se agrega una página pública o un archivo de datos que el sitio consuma,
# hay que sumarlo acá. Lo que no se copie a _site/ no se publica.

set -euo pipefail
cd "$(dirname "$0")/.."

echo "── Chequeo previo ──"
python3 monitor_leg_build.py --check
python3 scripts/build_radar_data.py --check
python3 scripts/build_caba_data.py --check
python3 scripts/check_cifras.py
python3 scripts/check_indicadores.py
python3 scripts/check_sintaxis.py
node scripts/build_provincias.js --check
node tests/test_provincias.js
node tests/test_visualizacion.js
node tests/test_sin_refs_n2.js
python3 -m unittest discover -s tests -p 'test_colisiones_n2.py'
python3 -m unittest discover -s tests -p 'test_radar_data.py'
python3 -m unittest discover -s tests -p 'test_monitor_ar.py'
python3 -m unittest discover -s tests -p 'test_*19dic*.py'
node tests/test_elecciones_2027.js
node tests/test_indicadores_api.js
node tests/test_caba_render.js
node tests/test_titulares.js
node tests/test_vigencias.js
python3 -m unittest discover -s tests -p 'test_vigencias.py'
node tests/test_poblacion_api.js
python3 -m unittest discover -s tests -p 'test_indicadores_incrementales.py'

echo "── Sitio público ──"
rm -rf _site
mkdir -p _site/data _site/scripts
cp index.html monitor_ar.html monitor_leg.html radar_eeuu_2026.html espana_29n.html g20.html 404.html _site/
cp data/radar_data.json data/caba_data.json data/espana_29n.json data/congreso_2027.json data/congreso_2027_mapa.json data/indicadores_api.json _site/data/
cp data/provincias_data.json data/provincias_secundarias.json data/poblacion_censo2022.json _site/data/
cp scripts/elecciones_2027.js scripts/indicadores_api.js scripts/vigencias.js scripts/poblacion_api.js _site/scripts/

python3 scripts/actualizar_indicadores.py --output _site/data/radar_data.json
python3 scripts/vigencias.py --publicar _site/data/vigencias.json

echo "_site/ generado con $(find _site -type f | wc -l) archivos"
