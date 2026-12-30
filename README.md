# Monitor AR — Opinión Pública Argentina

Repositorio de los tableros de seguimiento: opinión pública, monitor legislativo y radar electoral.

## Contenido

| Archivo | Tablero | Origen del HTML |
| --- | --- | --- |
| `index.html` | Sitio principal — indicadores de opinión pública | Edición directa |
| `monitor_ar.html` | Redirige a `index.html` (dirección anterior del Monitor AR) | Edición directa |
| `monitor_leg.html` | Monitor LEG — Presupuesto CABA | **Generado. No editar a mano** |
| `radar_eeuu_2026.html` | Radar Elecciones EEUU 2026 | Edición directa |

## Monitor LEG — modelo de actualización

Monitor LEG no se edita como HTML. Tiene tres piezas con roles separados:

| Pieza | Rol |
| --- | --- |
| `data/legislativo.json` | **Fuente de contenido.** Todo dato publicado sale de acá |
| `monitor_leg.template.html` | **Diseño.** CSS, interacciones y huella visual |
| `monitor_leg_view.py` | **Estructura.** Arma el cuerpo a partir del JSON |
| `monitor_leg_build.py` | **Generación y validación.** Produce `monitor_leg.html` de forma determinista |

### El artefacto de Claude es referencia de diseño, no fuente de publicación

Cuando el diseño se trabaja en un artefacto de Claude, de esa exportación **se toma el CSS y la estructura visual, no el HTML ni su contenido**. Las afirmaciones del artefacto no pasan al sitio sin cotejo previo contra fuente oficial. Ver `DISENO_CLAUDE.md`.

El artefacto puede ser un documento de trabajo interno con un estándar distinto del público. La versión publicada, en cambio, no reproduce:

- rótulos de uso interno;
- rótulos de auditoría, pendientes de cotejo o notas de verificación — van a `docs/` o a la PR, no a la página;
- resonancia mediática o latencias de medios sin método declarado;
- probabilidades sin método;
- **inferencia de voto en el recinto a partir de firmas de dictamen;**
- predicciones de quórum o sumas de alianzas.

La identificación editorial se escribe «Social Listening GA», nunca la abreviatura.

El generador bloquea el build si detecta en el HTML los términos `auditoría`, `auditoria`, `sin verificar`, `pendiente de cotejo` o `prob.`.

### Rol de Claude en la actualización

Claude es opcional. Cuando se usa, recibe solo los registros que cambian y los extractos oficiales suficientes, y devuelve **una propuesta en JSON** con: ID, valor anterior, valor propuesto, URL, localización en la fuente y motivo. No regenera el HTML ni recibe el repositorio o el historial completo.

### Procedimiento

El proceso completo, con los siete pasos obligatorios, está en **`PUBLICACION.md`**. Resumen:

1. Rama y PR. Cotejar cada afirmación nueva o modificada en fuente oficial, y revisar si los registros vigentes siguen válidos al nuevo corte.
2. Publicar solo registros cotejados, distinguiendo anuncio, proyecto, dictamen, sanción, adjudicación e inicio efectivo.
3. Actualizar datos, fuentes y corte. Registrar la revisión en `revision`, con la huella SHA-256 del contenido canónico.
4. `python monitor_leg_build.py` y luego `python monitor_leg_build.py --check`. Probar escritorio y móvil, filtros y enlaces.
5. Describir en la PR qué cambió y con qué evidencia. Mezclar solo después de la revisión humana.
6. Verificar la publicación: ejecución del workflow, URL pública, fecha de corte y filtros.

La huella SHA-256 detecta cambios posteriores a la revisión; no certifica veracidad. El control automatizado no reemplaza el cotejo editorial humano.

## Deploy — dos rutas con el mismo chequeo previo

| Ruta | Mecanismo |
| --- | --- |
| GitHub Pages | `.github/workflows/pages.yml` ejecuta `scripts/build_site.sh`; publica desde main solo si pasa el chequeo. Las PR ejecutan el chequeo sin publicar Pages. |
| Netlify | `netlify.toml` define el mismo comando de build y el directorio `_site/` como salida. |

El script ejecuta los chequeos de Monitor LEG, Radar y CABA, controles de cifras, indicadores y sintaxis, y las pruebas de Radar. Construye `_site/` mediante una lista explícita de archivos públicos. La documentación y los extractos de trabajo no forman parte de esa salida. Estas afirmaciones describen la configuración versionada; no certifican la configuración efectiva ni el estado de un deploy en Netlify. No fusionar ni desplegar a producción sin autorización explícita.

## Monitor AR — datos y gobernanza

`index.html` consume `data/radar_data.json`, generado por `scripts/build_radar_data.py` desde extractos, antecedentes y mapping. No editar manualmente los valores del HTML o del JSON generado. Los controles actuales comprueban reproducibilidad y parte de la integridad, no sustituyen la validación documental de cada indicador.

Consultar antes de intervenir:

- [Reglas metodológicas](docs/REGLAS_METODOLOGICAS.md): criterio vigente y requisitos de publicación.
- [Circuito de datos](docs/MONITOR_AR_DATOS.md): procedimientos y fuentes de los datos.
- [Hoja de ruta](docs/HOJA_DE_RUTA.md): estado y alcance de la implementación.
- [Bitácora](docs/BITACORA_MONITOR_AR.md): decisiones, resultados y reservas.

Monitor AR admite informes originales y resultados atribuidos a consultoras por medios periodísticos identificables, aun sin PDF original (adenda V7, 17/12/2026; comparabilidad secundaria MEDIA como máximo y controles de elegibilidad vigentes). Consultar las reglas antes de incorporarlos; esta decisión no habilita escrituras ni despliegues automáticos.

Monitor AR y Monitor LEG conservan circuitos y alcances separados. Las bases maestras y documentación original se consultan en su ubicación autorizada; no se crean copias maestras alternativas en el repositorio.

## Documentación

| Archivo | Contenido |
| --- | --- |
| `PUBLICACION.md` | Proceso obligatorio previo a cada publicación |
| `DISENO_CLAUDE.md` | Alcance de la adaptación visual y corrección del mapa de bancas |
| `REVISION_PREGUNTAS.md` | Criterios editoriales para preguntas y controversias |
| `docs/` | Reglas, plan, bitácora y antecedentes históricos de auditorías y actualizaciones |
