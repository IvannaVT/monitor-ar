# Proceso previo a cada publicación de Monitor LEG

La adaptación del diseño exportado de Claude usa `monitor_leg_view.py` para la estructura y `monitor_leg.template.html` para estilos e interacciones. Ver `DISENO_CLAUDE.md` para el alcance visual y la corrección del mapa de bancas a siete bloques y 60 integrantes. No se importan predicciones de voto ni mediciones de impacto sin respaldo.

## Ajuste de lectura y móvil · 26/10/2026

Cambio de diseño autorizado por la usuaria: cuerpo de 16px, tarjetas de 1rem, fuentes enlazadas con mayor contraste, espaciado y foco visibles, botones de al menos 44px. A 640px o menos, mosaicos en una columna y tablas como fichas etiquetadas conservando filtros. Se actualiza solo la huella CSS; no cambia el contenido legislativo ni el corte de datos. Se mantiene «Repercusión» en la bajada. Comprobar 320, 390, 640, 768 y 1280px, ausencia de desborde y los filtros antes de cerrar la publicación.

La página pública es un monitor legislativo. No lleva rótulos de auditoría. El registro de comprobaciones y los pendientes permanecen en GitHub, fuera del artefacto público desplegado.

## Legibilidad para lectura semanal · 30/11/2026

Cambio de diseño autorizado por la titular para la lectura semanal. Solo cambian la vista, la plantilla y la huella CSS; no cambian el contenido legislativo, el corte ni `contenido_sha256`. El registro del panorama que ya se muestra como aviso superior deja de repetirse como tercera tarjeta de la Síntesis; la información sigue en el aviso, con sus fuentes. La tabla de posiciones se ordena por fecha, de la más reciente a la más antigua. Las tarjetas dejan de estirarse a la altura de la vecina. Los dos proyectos sancionados se agrupan arriba y Belgrano Sur ocupa el ancho completo. La numeración C-NN no se corta en dos líneas. El aviso superior pasa a 14,4px en escritorio y los párrafos de seguimiento y agenda tienen una medida máxima de 90 caracteres. «Posiciones por bloque» plegable · 01/12/2026: la tabla y sus filtros inician plegados bajo «Ver los N planteos»; los enlaces a #posiciones la abren. Seguimiento en mosaicos · 01/12/2026: cada hito muestra su título, una o dos frases clave y las fuentes; el resto del texto queda en «Ver detalle», sin cambiar el contenido. Regla de la titular: siempre minimizar texto. Ajuste táctil · 01/12/2026: en pantallas táctiles, de cualquier ancho, la navegación interna, los filtros y los títulos desplegables del panorama miden al menos 44px; las etiquetas de bloque pasan a 11,5px y la numeración C-NN a 12px. Solo cambian la plantilla y la huella CSS. Verificado con `scripts/monitor_leg_render_check.py`. «Lo último» al inicio · 01/12/2026: bloque bajo el aviso superior y la navegación interna (que queda visible en la primera pantalla del móvil) con los 4 registros más recientes por fecha estructurada (2 de la agenda y 2 planteos), de más nuevo a más antiguo; no se infieren fechas que el registro no tiene. Regla de la titular: lo más reciente, es decir lo último ocurrido, va al inicio de la página. Solo cambia la vista. Regla de la titular (01/12/2026): siempre, antes de actualizar Monitor LEG, revisar las novedades del Excel maestro y listar lo relevante que el sitio no incluye; figura en el paso 2 de `docs/ACTUALIZACION-SEMANAL.md`. Excel maestro «Monitoreo Proyecto Presupuesto CABA 2027» (se actualiza automáticamente; usar siempre este enlace y no copias): https://docs.google.com/spreadsheets/d/1K-pzEJJzUV3wuQjuwrvOAJgCC8E5Oovlw72TKni_csM/edit?gid=1067377820#gid=1067377820 Regla de la titular (01/12/2026): siempre revisar la versión móvil (responsive) antes de dar por lista una actualización o un cambio de diseño. Corte 01/12/2026 (revisión registrada por indicación de la titular; la verificación de fuentes la hizo Claude, sin cotejo propio de la titular): plazos de observaciones actualizados según las fichas oficiales (consulta 01/12) y tres novedades nuevas (N-04 Letra P, N-05 Legislatura, N-06 Tiempo Argentino). Quedó afuera la media sanción del Presupuesto nacional del 27/11 por falta de fuente oficial y cifras discrepantes. Corte 02/12/2026 (revisión registrada por indicación de la titular; la verificación de fuentes la hizo Claude, sin cotejo propio de la titular): sesión ordinaria convocada para el 3/12 (ficha de sesión de la Legislatura), plazos según las fichas del 02/12. Las cinco fichas se releyeron el 02/12; la del 3080-J tiene el despacho 924 y plazo finalizado (una primera lectura del día había indicado lo contrario y se descartó). Circuito semanal en `docs/ACTUALIZACION-SEMANAL.md`.

## Fuente única y roles

### Vista compacta · 28/10/2026

Por pedido de la titular se compacta la nueva versión del 28/10: menor espacio entre tarjetas y secciones, controles de cabecera en una fila cuando caben y debates en dos columnas de escritorio. Las fichas móviles agrupan bloque/actor y tema/fecha en pares, con planteo y fuente a todo el ancho. Se mantienen el texto de preguntas a 16px en móvil, foco visible, modos claro/azul oscuro y controles de al menos 44px en móvil.

Actores, inventario de fuentes y contexto ampliado pasan a desplegables nativos, cerrados al iniciar. Las fuentes de cada registro siguen visibles. Se conservan las 22 preguntas, siete ejes, tres novedades, ocho rondas y todos los enlaces. Se acortan seis resúmenes conservando atribución, fechas y alcance de las cifras. No se cambia la fecha de corte ni se añaden afirmaciones. La actualización de la huella CSS corresponde a esta solicitud explícita de diseño.

Comprobar escritorio/móvil, despliegue de ambas áreas de contexto, todos los filtros, paneles Agenda/Rondas, retorno al inicio y ausencia de desborde antes de fusionar.

`data/legislativo.json` es la fuente de Monitor LEG. `monitor_leg.template.html` conserva el diseño. `monitor_leg_build.py` genera `monitor_leg.html` de forma determinista. No modificar manualmente el HTML generado.

Claude es opcional: recibe solo registros que cambian y extractos oficiales suficientes, y devuelve una propuesta JSON con ID, valor anterior, valor propuesto, URL, localización en la fuente y motivo. No regenerar HTML ni enviarle el repositorio o el historial completo. No se integra una API paga ni se crean secretos.

## Antes de cada actualización

1. Crear rama y PR. Revisar en fuentes oficiales cada afirmación nueva o modificada. Registrar fecha del evento y de consulta; distinguir anuncio, proyecto, dictamen, sanción, adjudicación e inicio efectivo. Revisar también si los registros mantenidos siguen vigentes al nuevo corte.
2. Publicar solo registros cotejados. Las citas requieren documento y página o video y minuto. Las cifras requieren período, unidad y contexto. No publicar probabilidades sin método ni inferir votos a partir de firmas de comisión. Retirar de la versión pública lo que no pueda sustentarse; conservar los antecedentes y pendientes en docs o en la PR.
3. Actualizar los datos, las fuentes y el corte. Después del cotejo, el responsable registra la revisión en `revision`, incluida la huella SHA-256 del contenido canónico (JSON sin `revision`, claves ordenadas, UTF-8, sin espacios entre separadores). La huella detecta cambios posteriores; no certifica la veracidad por sí misma.
4. Ejecutar `python monitor_leg_build.py` y `python monitor_leg_build.py --check`. Comparar la vista en escritorio y móvil, probar todos los filtros y revisar enlaces. Confirmar que el diseño no fue alterado.
5. Describir en la PR qué cambió y qué evidencia lo respalda. Revisar el diff y la comprobación de GitHub Actions. Mezclar únicamente después de esta revisión. El control automatizado no reemplaza el cotejo editorial humano.
6. GitHub Pages usa como origen GitHub Actions. El workflow `.github/workflows/pages.yml` vuelve a comprobar los archivos del commit de main y publica solo si pasa. El job de despliegue depende del job de chequeo; las PR no despliegan. Una edición de contenido sin nueva revisión o un HTML desactualizado bloquea la publicación de esa versión.
7. Tras el despliegue, comprobar ejecución, URL pública, fecha de corte y filtros. Si falla, revertir el commit de merge y comprobar de nuevo. No usar otra ruta de publicación que omita el chequeo.

GitHub Pages y Netlify construyen el sitio público en `_site/` mediante `scripts/build_site.sh`. La lista de archivos publicados es:

- Páginas: `index.html` (único tablero vigente de Monitor AR), `monitor_ar.html` (redirección de la dirección anterior a `./`, no un tablero), `monitor_leg.html`, `radar_eeuu_2026.html`, `espana_29n.html`, `g20.html` y `404.html`.
- Datos: `data/radar_data.json`, `data/caba_data.json`, `data/espana_29n.json`, `data/congreso_2027.json`, `data/congreso_2027_mapa.json`, `data/indicadores_api.json`, `data/provincias_data.json` y `data/vigencias.json`. El build actualiza `_site/data/radar_data.json` y genera `_site/data/vigencias.json`. `data/indicadores.json` se conserva en el repositorio para la prueba de regresión, pero no se publica: ninguna página vigente lo consume.
- JavaScript: `scripts/elecciones_2027.js`, `scripts/indicadores_api.js` y `scripts/vigencias.js`.

La documentación interna, la plantilla, los generadores y las bases de trabajo no se incorporan a `_site/`. El build común incluye controles de Monitor LEG y Monitor AR, incluida la regresión de la redirección anterior; los chequeos automáticos no certifican por sí solos la veracidad ni la comparabilidad metodológica de los indicadores.

La redirección conserva la consulta y el fragmento con JavaScript. Sin JavaScript, el `meta refresh` conduce a la página principal sin preservar explícitamente la consulta ni el fragmento; queda también un enlace directo. No habilita la navegación interactiva sin JavaScript. Las PR generan vistas de revisión, no despliegan GitHub Pages; la fusión y publicación requieren autorización expresa de Ivanna («Publicá»).

## Versión del 26/10/2026

Para preguntas y controversias, priorizar registro oficial y publicaciones del propio actor. Si la atribución solo aparece en prensa, identificarla. La fuente acredita el planteo, no la veracidad de la acusación. Usar síntesis sin comillas y no presumir falta de respuesta. Distinguir fecha del hecho, cobertura y consulta. Las palabras clave son selección editorial; indicar si pertenecen a agenda posterior o general. Ver `REVISION_PREGUNTAS.md`.

Se reemplazaron antecedentes sin evidencia accesible por hechos respaldados: exposiciones ministeriales, estado de expedientes, composición completa y cronograma anunciado de Línea F. Se conservaron colores, clases, mosaicos y filtros. Cambiaron los textos, el número de filas y la longitud de la página. El registro histórico está en `docs/AUDITORIA-2026-10-26.md`.


## Criterio editorial de enlaces · 14/12/2026

Cuando el título de una fuente no coincida directamente con el tema analizado, el texto visible del enlace deberá indicar qué información se utiliza y en qué tipo de documento está incluida, sin presentar una noticia institucional como si fuera un acta o un registro de votaciones. Conservar ambas fuentes cuando una documente declaraciones y la otra los resultados parlamentarios. No cambiar el destino ni eliminar referencias históricas por este ajuste de rotulación.
