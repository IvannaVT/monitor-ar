# Actualización semanal de Monitor LEG

Complementa `PUBLICACION.md` (que manda ante cualquier diferencia) con el circuito de una corrida semanal. Insumo de trabajo: la planilla «Monitoreo Proyecto Presupuesto CABA 2027» (pestañas «Estado actual», «Histórico», «Categorías», «SL_GA», «SL_Datos»). La planilla orienta; lo que se publica surge del cotejo con fuentes oficiales.

## Reglas que no cambian

- No se edita `monitor_leg.html`: se genera. Solo se toca `data/legislativo.json`.
- No se toca `monitor_leg.template.html` ni `monitor_leg_view.py` en una corrida de contenido. Un cambio de diseño es otra PR, pedida de forma expresa, que actualiza `css_sha256`.
- Todo registro lleva estado `verificado` y fuentes del catálogo. Lo que no se pueda sustentar no se publica; queda en la PR o en `docs/`.
- Se distinguen proyecto, dictamen, sanción, promulgación, publicación, adjudicación e inicio efectivo. Se conservan cifras, unidades y períodos.
- Un planteo atribuido por prensa se identifica como tal. No se infieren votos de firmas de dictamen ni se publican probabilidades.
- La huella `contenido_sha256` detecta ediciones posteriores a la revisión. No certifica veracidad: la revisión editorial es humana.

## Pasos

1. **Rama y PR.** `git switch -c corte-AAAA-MM-DD` desde `main`.
2. **Candidatos desde la planilla.** Regla de la titular: siempre, antes de actualizar, revisar las novedades del Excel maestro y listar lo relevante que el sitio no incluye. Planilla viva (se actualiza sola; no usar copias): https://docs.google.com/spreadsheets/d/1K-pzEJJzUV3wuQjuwrvOAJgCC8E5Oovlw72TKni_csM/edit?gid=1067377820#gid=1067377820 Leer «Estado actual» y, por cada tema, la fila de origen en «Histórico» comparada con el corte anterior comparable. Lista de trabajo: hecho nuevo, cambio en tema abierto, antecedente incorporado, control sin novedades, evidencia de cierre. Sin corte comparable, la evolución queda sin determinar. Para preguntas y menciones, volver a «SL_GA» por ID de observación.
3. **Cotejo oficial.** Cada afirmación nueva o modificada se verifica en la fuente primaria: sitio de la Legislatura (expediente, despacho, versión taquigráfica o video con minuto), Boletín Oficial, comunicados del GCBA. Registrar fecha del hecho y fecha de consulta. Revisar también si los registros que se mantienen siguen vigentes al nuevo corte (plazos vencidos, sanciones, fechas de sesión).
4. **Editar `data/legislativo.json`.** Actualizar `corte`, los registros y el catálogo `fuentes` (HTTPS; dominios `.gob.ar` o la lista del generador; `consultada` ≤ `corte`). IDs únicos, no reutilizar. Un cambio de dominio de prensa o de actor exige ampliar la lista de `monitor_leg_build.py` en una PR aparte.
5. **Revisar qué cambió.** `python scripts/monitor_leg_cambios.py` lista altas, retiros y modificaciones por sección, avisa de fuentes consultadas después del corte e informa la huella calculada. Pegar esa salida en la PR.
6. **Registrar la revisión.** Tras el cotejo, la persona responsable completa en `revision`: `estado: aprobado`, `fecha` igual al corte, `responsable` (nombre y alcance del cotejo) y `contenido_sha256` con la huella del paso 5. Aprobar es un acto humano: no lo hace un script ni Claude.
7. **Generar y comprobar.** `python monitor_leg_build.py` y `python monitor_leg_build.py --check`. Si falla `--check` por contenido, falta registrar la huella; si falla por diseño, alguien tocó la plantilla.
8. **Control visual.** Regla de la titular: siempre revisar el móvil. `python scripts/monitor_leg_render_check.py --capturas capturas/` (requiere `pip install playwright` y Chrome). Verifica 320, 390, 640, 768 y 1280 px, ambos temas, ausencia de desborde, filtros por bloque, paneles Agenda y Rondas y numeración C-NN. Mirar las capturas: el script no juzga si el texto se lee bien.
9. **PR.** Describir qué cambió y la evidencia de cada cambio (enlace + localización en la fuente). Esperar el chequeo de GitHub Actions. Mezclar solo después de la revisión del diff.
10. **Después del despliegue.** Abrir la URL pública y confirmar fecha de corte, filtros y panel Agenda. Si falla, revertir el commit de merge y volver a comprobar.

## Qué le pide el responsable a Claude en la corrida

Claude propone, no publica. Se le entregan solo los registros que cambian y los extractos oficiales suficientes (no el repositorio completo), y devuelve para cada propuesta: ID, valor anterior, valor propuesto, URL, localización en la fuente y motivo. Las diferencias entre lo que dice la planilla y lo que dice la fuente oficial se muestran con ambas referencias y se marcan «requiere validación». Lo que el texto oficial no permite afirmar se consigna «Información oficial insuficiente / requiere validación» y no se publica.

## Qué mirar en el texto antes de cerrar

- El mismo hecho no debe repetirse en tres bloques con distinta redacción: si un aviso superior lo cubre, las novedades y el seguimiento aportan solo lo adicional (monto, artículo, plazo).
- Los registros de seguimiento se leen mejor con una idea por registro y las cifras al final. Un párrafo de más de cuatro líneas suele ser dos registros.
- Cada fecha lleva su significado: hecho, publicación, consulta o cobertura.
- Retirar de «Seguimiento» lo ya ocurrido cuando solo repite lo que dice «Novedades» o la cronología.
