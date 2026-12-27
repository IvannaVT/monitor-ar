# Monitor AR — bitácora de gobernanza

Registro incremental. No sustituye las bases maestras ni las bitácoras de auditoría de origen. Esta síntesis distingue hechos constatados en el repositorio de resultados reportados por otros responsables. Los antecedentes versionados se conservan intactos.

## 14/12/2026 — Cierre documental y control de escritura (informado por Claude)

- Auditoría de imagen y pares, recuperación complementaria y altas/correcciones de N1 y N2 completadas según el informe de ejecución. Últimas ocho altas informadas; no se modificó el generador ni el sitio.
- Control de escritura posterior informado como coincidente con las celdas autorizadas. Diferencia de 54 frente a 57 registros de D'Alessio explicada por tres altas posteriores.
- Balance informado: 19 pares favorables y 17 desfavorables recuperados. No son todos comparables ni publicables. El resto de los recuperados no fue reclasificado individualmente. No interpretar ese balance como cobertura nueva ya publicada.
- Comparables sin reserva según el informe de cierre: favorable D'Alessio nominal mayo, septiembre y octubre; AtlasIntel nominal octubre. Desfavorable D'Alessio nominal septiembre y octubre; AtlasIntel nominal octubre. AtlasIntel nominal noviembre se propuso publicable solo con reserva: requiere revisión de la discrepancia de campo y decisión explícita. No es aprobación de despliegue.
- Verificaciones manuales aportadas: Zentrix junio imagen negativa 56,1% frente a 56,2% retrospectivo; ESPOP mayo 58% por suma autorizada de 47% y 11%; AtlasIntel nominal octubre aprobación 36,2% y desaprobación 60,6%, sin duplicar redondeos. Documentos de 2025 identificados como tales no acreditan olas de 2026. No eliminar antecedentes.

### Reservas documentales que siguen abiertas

| Serie | Reserva |
| --- | --- |
| ESPOP noviembre | Universo y estratificación no contrastados; primera publicación original pendiente. |
| AtlasIntel | Campo de noviembre en disputa (23–27 frente a 25–29/11); identidad de la ola de septiembre pendiente. |
| D'Alessio julio | Universo exacto pendiente. |
| QMonitor | Porcentajes históricos no cotejados contra cada edición; ficha de julio, inicio de campo de octubre y fechas de publicación pendientes según corresponda. |
| Zentrix | Fechas originales de publicación sin acreditación suficiente para algunas olas. |
| Giacobbe, DC, Zuban, Rubikon, RDT y Trends | Pendientes de fechas e identidad previamente registrados. RDT agosto: muestra de 1.827 frente a 1.286 según referencias secundarias; no resolver arbitrariamente. |

Conservar las reservas en la auditoría; no imputar fechas ni declarar pares comparables sin respaldo. No reabrir una auditoría general para cerrar esta etapa técnica.

## 14/12/2026 — P0: diagnóstico de solo lectura (ChatGPT)

- Main de referencia: `ca3016481131b6e2d5daecd0e0aab6dcdbdf7125`. Inventario: 66 entradas del árbol, 11 Markdown. Reglas dispersas; no se localizaron los documentos de consolidación ni la bitácora de Claude en ese árbol.
- `scripts/pares_imagen_gestion.py`: utiliza mes nominal, no recibe fecha de publicación ni observaciones, puede aceptar dos universos vacíos, prioriza menor fila y detecta ciertas réplicas por coincidencia numérica. QSocial/QMonitor se normalizan de modo separado.
- `scripts/build_radar_data.py`: asigna desde mes nominal en el ámbito revisado, conserva histórico y aplica mapping. `data/radar_mapping.json`: 212 asignaciones IMG/GESTION y ejes hasta noviembre. La revisión de código no es una ejecución de pruebas.
- `netlify.toml` y `.github/workflows/pages.yml` invocan `scripts/build_site.sh`, que verifica generadores y pruebas y usa una lista blanca de archivos. La documentación anterior de README no reflejaba esa configuración; no se inspeccionó el panel efectivo de Netlify.
- No se escribieron bases ni se modificó código, JSON o producción durante P0.

## 14/12/2026 — P1: consolidación documental autorizada

Alcance autorizado: crear rama `docs/monitor-ar-gobernanza`, centralizar reglas, hoja de ruta y bitácora; actualizar README y circuito de datos, preservar antecedentes, abrir PR para revisión. No modificar código, bases, JSON, diseño ni producción. No fusionar sin autorización. Por tratarse de un repositorio público, no añadir enlaces a documentos restringidos ni trasladar archivos internos; esta bitácora es una síntesis, no una copia de toda la auditoría.

**Siguiente etapa:** revisión de la propuesta documental; luego diseño del esquema y autorización independiente de P2. Las pruebas del generador corregido aún no se ejecutaron.

## 16/12/2026 — Actualización esencial (Claude, por delegación de Ivanna)

Rama `feat/monitor-ar-esencial-20261216`. Sin fusión ni publicación.

- Extractos alineados con correcciones de N2: AtlasIntel septiembre (ID, universo, título y archivo), categorías CELAG 1228/1229, Zentrix junio 56,1 (antes 56,2), universo y muestra Zentrix 1546–1549, IDs de imagen nacional sin `_NAC`.
- Duplicados confirmados en N2 excluidos del extracto de pares; los originales no se modifican.
- AtlasIntel septiembre: imagen 38/59 (filas 2455–2456, verificada en el informe de septiembre, p. 33) incorporada a pares con la ola de 1203–1204.
- CELAG octubre 60,7: rótulo «Gestión nacional negativa» y nota «valoración negativa (incluye regular mal)», por decisión de Ivanna.
- Mes de referencia: nominal de portada, por instrucción de Ivanna. `REGLAS_METODOLOGICAS.md` en `main` todavía indica publicación original: pendiente de actualizar.
- No incorporado: datos de diciembre (Mide, Pulso, QSocial). Pendiente de decisión. Filas marcadas 142, 143, 1206, 1337, 1364, 1573, 2152 y 2154: sin cambios respecto de lo publicado.

## 16/12/2026 — Adopción V7 y sincronización documental autorizada

Ivanna autoriza sincronizar los cuatro documentos de gobernanza con Prompt Maestro Claude V7 y Protocolo GPT V7, preservando antecedentes. La revisión es exclusivamente documental, desde main `60a0d78f880be5c28c95b861efd71b4a70bc4700`; no autoriza bases, código, mapping, JSON, diseño ni fusión/producción. El V6 queda sustituido como instrucción operativa. Decisiones: mes nominal acreditado de portada (sustituye publicación original del 14/12); publicación/campo conservados como metadatos de trazabilidad, no criterio público de mes; mínimo tres mediciones consecutivas metodológicamente equivalentes; Gestión Nacional positiva/negativa común para aprobación/valoración sin equiparar instrumentos; QSocial retrospectivo separado de QMonitor; no sumar agregados con componentes; exclusión transversal de duplicados confirmados, preservando originales; no publicar inconsistencias temporales no resueltas. CELAG octubre 60,7 conserva valor y nota de valoración negativa que incluye regular mal. Pulso 2541/2542: excepción individual de literal no disponible, no de elegibilidad o pares. Decisión sobre otros valores discrepantes pendiente. Las decisiones metodológicas no son constatación de implementación.

**Distribución V7:** GPT releva fuentes secundarias en solo lectura, coteja N1/N2 y transfiere propuestas; Claude detecta y extrae originales en Drive (lunes 08:37), consolida, escribe solo con autorización de Ivanna y verifica; GPT integra, audita y prepara revisión técnica; Ivanna autoriza publicación mediante «Publicá». Transferencias bidireccionales autosuficientes, sin reauditar informes cerrados. Claude ya verificó las cinco incidencias selectivas según Ivanna; no repetirlas. Cualquier delegación excepcional debe ser explícita. No se cambian automatizaciones por esta intervención.

**Estado posterior al antecedente #109:** la anotación anterior «Sin fusión ni publicación» describe el estado informado al preparar aquel lote, no el actual. GitHub confirma PR #109 cerrado y fusionado en `60a0d78f880be5c28c95b861efd71b4a70bc4700` el 16/12; no se comprueba producción aquí. Auditoría técnica posterior: revisión 6375002201, sin commits ni cambios de datos. 67→73 pares, 34→39 cambios en JSON, no prueba de comparabilidad. Los cuatro pares Zentrix jun–sep y tres cambios requieren reserva de identidad/continuidad; AtlasIntel septiembre valores acreditados, falta separar fuente retrospectiva de ola primaria; 2377 Pulso sigue operativo en Radar aunque duplicado confirmado, debe apuntar a 1950; CELAG 1228/1230 excluidos de pares, control global pendiente. M&F junio, ocho marcas temporales y altas diciembre quedan pendientes de sincronización según hoja de ruta. Se conserva la rama experimental P2 y su bitácora como antecedente independiente, sin fusionarla; sus cifras y clasificaciones preliminares no certifican el producto vigente.

**Control de disparadores:** `pages.yml` ejecuta chequeo ante PR, despliegue Pages solo en main fuera de PR; `inflacion-ar.yml` restringe PR/push a archivos de datos/código relevantes (estos cuatro Markdown no coinciden); `netlify.toml` invoca build común sin filtro documental. Para evitar preview/build innecesario se utiliza `[skip netlify]` en commit y título del PR conforme al mecanismo oficial. No se modifica configuración ni se solicita despliegue. No se inspecciona configuración externa de Netlify; no afirmar estado efectivo sin evidencia. Rama documental `docs/monitor-ar-v7-20261216`; el PR queda para revisión humana sin fusión automática.

## 16/12/2026 — Conciliación de PR #110 con V7

PR #111 fusionado en main (`bd94f0b547bf16af25a33c8ad46043f719f107fd`). Se preservan las reglas V7 y se incorporan los antecedentes reportados en la rama #110 a continuación, sin certificar las escrituras en maestros ni la elegibilidad de las series. Las reservas temporales, de universo y de continuidad siguen sujetas a V7. La resolución de conflictos no autoriza fusión ni publicación de #110.

### 16/12/2026 — Equipo Mide y criterio de fecha (misma rama)
- REGLAS §2 y MONITOR_AR_DATOS: la referencia es el mes nominal de portada (decisión de Ivanna). Fuentes secundarias válidas incluyen encuestas-argentinas.com.
- Mide octubre (secundaria: Perfil 17/11 e Infoplatense 10/11; campo 28/10–6/11, n=1911): imagen 39/59; gestión 31/55 (regular 14 aparte). encuestas-argentinas lista el estudio solo con voto.
- Mide diciembre (N2 2534–2537, informe propio): imagen 41/55; gestión 34/52. El informe no declara universo.
- Sin edición de Mide de noviembre identificada. N1 y N2 sin cambios.

### 16/12/2026 — Encabezado, G20 y notas (pedido de Ivanna)
- Encabezado y pie: corte al 16/12/2026. IPC Nación nov-26 desde el informe de INDEC del 15/12: 1,5% mensual, 28,3% acumulado, 31,9% interanual; núcleo 1,4%, regulados 2,6%.
- Botón 29N reemplazado por G20 (g20.html, en preparación). espana_29n.html se conserva publicada, sin botón.
- Nuevas notas metodológicas: universos por fuente (según N2) y aclaraciones CELAG y Mide; texto visible reducido.

### 16/12/2026 — Lectura y navegación (pedido de Ivanna)
- Señales clave: la explicación se abre desde «Cómo leerlo», junto al título. Imagen: los textos al pie de los cuadros se abren desde «Ver notas».
- «Intención de voto» sin itálica. Próxima publicación IPC Nación (dic-26): 14/01/2027 16:00, según calendario INDEC citado por iProUP.

### 16/12/2026 — Cierre de pendientes (pedido de Ivanna)
- Pulso Research diciembre (N2 2539–2542): imagen 36,4/61,0; gestión 35,7/61,4. No se agregan pares.
- Diciembre queda parcial y no reemplaza la comparación de noviembre. Explanans y QSocial de diciembre no entran a series.
- Nota metodológica: el 38,7 de CELAG incluye regular bien. Semáforo: corte unificado al 27/11.
- Pendiente de autorización: Mide octubre en N2 e IPC noviembre en N1/N2.

### 16/12/2026 · Altas autorizadas en bases maestras
- N2 filas 2616–2618: IPC noviembre INDEC (1,5 mensual; 31,9 interanual; 28,3 acumulado). N1 fila 435.
- N2 filas 2619–2622: Mide, campo 28/10–6/11, imagen 39/59 y gestión 31/55 (fuente secundaria, MEDIA), mes 10. N1 fila 477 actualizada (6 indicadores).
- Las notas anteriores que daban estas cargas como pendientes quedan cerradas.
- Reservas: la ola conserva el ID EQUIPOMIDE_2026_11_NAC y sus filas previas figuran como noviembre; en el repo se la identifica como EQUIPOMIDE_2026_10_NAC. N1 «IPC noviembre 2026» (file_id de ipc_11) parece duplicado del IPC de octubre. No resueltos.
- Incidencia corregida: el alta en N1 insertó una fila y una actualización cayó en ESPOP; se restauraron sus valores y la numeración.

## 16/12/2026 — PASO (pedido de Ivanna: «Integra a Monitor Ar»)
- Intención de voto: cuadro «¿Eliminar las PASO?» con cuatro mediciones leídas en originales de Drive (Isasi-Burdman jun y jul, Trends sep, Pulso nov). Sin gráfico, serie ni tendencia: preguntas distintas y menos de tres olas equivalentes.
- Fuera: Management & Fit may (informe marcado confidencial), julio de M&F y Trends (solo fuente secundaria), Synopsis y Casa Tres (solo prensa), La Sastrería dic (pregunta inversa, sin ficha técnica).
- Cifras cotejadas contra los originales; check_cifras no las verifica (no hay filas en N2). Pendiente: carga en N1/N2, con autorización.
- Sin PR, fusión ni despliegue.

## 16/12/2026 — PASO según actores (La Sastrería)
- Autorizado por Ivanna: 1 fila en N1 (fila 494) y 22 en N2 (filas 2623–2644), releídas después del alta.
- Intención de voto: mosaico «PASO: qué cambia según cada actor» (paráfrasis de la interpretación de la consultora) y la pregunta «¿Deben existir las PASO?». Sin ficha técnica; no se une a las series ni al cuadro «¿Eliminar las PASO?».
- La nota «Sin PR, fusión ni despliegue» de la entrada anterior quedó superada: PR #115 fusionado y publicado.
- Esta entrada: pull request sin fusionar ni publicar.

## 16/12/2026 — Leyenda del mosaico de PASO
- PR #116 fusionado (a612ac3) y publicado; queda superada la nota «sin fusionar ni publicar».
- Pedido de Ivanna: se quitó «Es interpretación de la consultora, no encuesta.»; la leyenda queda como «Análisis de escenarios de La Sastrería». También se quitó «resumido».

## 16/12/2026 — PASO: versión integrada (pedido de Ivanna: «adecua la d al monitor»)
- Reemplaza el mosaico por actor: selector Con/Sin PASO, actores desplegables, calendario 2027 (lámina del calendario de La Sastrería, verificada visualmente) y contexto. Se conservan Buenos Aires, «ningunos» y la tabla «¿Deben existir las PASO?».
- «Gana» y «Arriesga» son síntesis propia y así se rotula. Riesgo país: cifra del informe, no verificada con otra fuente.
- El bloque pasa al inicio de «Intención de voto», enmarcado en un recuadro.
- Publicado a pedido de Ivanna («publica»).

## 16/12/2026 — Orden de «Intención de voto»
- A pedido de Ivanna: primero el mosaico de indicadores (LLA, PJ, consultoras, brecha) y después el bloque de PASO. Sin cambios de datos.

## 16/12/2026 — App G20 Miami en g20.html (pedido de Ivanna)
- Reemplaza la página «En preparación» por la app de 3 módulos (React + Tailwind, archivo único).
- La cobertura no suma lo «en carpeta» (YPF/EXIM, centro de cómputo): no paga vencimientos del Tesoro.
- Vencimientos 2027 (US$ 24.900M): estimación privada citada en prensa. Sin verificar: bilaterales de Lula, omisión de agenda urbana.
- Incluye el reorden de «Intención de voto». Título «Qué se derrumbó en el G20», estética del sitio.
- Publicado a pedido de Ivanna («subelo a la pagina»).

## 16/12/2026 — G20: fuentes en el pie (pedido de Ivanna)
- Pie «Fuentes» en una oración, con el texto indicado por Ivanna; se quitó «Las lecturas para Hacienda son análisis propio». Publicado a pedido de Ivanna («si»).

## 16/12/2026 — G20: lugar junto a la fecha (pedido de Ivanna)
- «14 y 15 de diciembre de 2026 · Doral, Miami». Publicado a pedido de Ivanna («fusionar y publicar»).

## 16/12/2026 — G20: el logo vuelve al Monitor (pedido de Ivanna)
- «MonitorAR» es enlace al inicio, sin cambio de aspecto. Publicado a pedido de Ivanna («si a todo»).

## 16/12/2026 — G20: sin menciones «para Hacienda» (pedido de Ivanna)
- Se quitaron de la página G20. Publicado a pedido de Ivanna («Si»).

## 17/12/2026 — G20: pasada de precisión (pedido de Ivanna)
- Contador fijo 19/21, encuadres, ceros, FMI aprobado frente a swap contingente, EXIM, escenarios rotulados y fuentes enlazadas.
- Reservas: US$ 24.900M figura como estimación privada por indicación de Ivanna; La Nación e Infobae lo atribuyen al programa financiero oficial. El 17/12 China informó que trabaja en prorrogar la tregua; el texto de 10 ene no lo recoge.
- Sin abrir: AP (bloqueado) y Cancillería de Brasil (pide captcha).
- Actualización 17/12: Ivanna aprobó corregir ambas reservas (programa financiero oficial con fuente Infobae; declaración china del 17/12 sumada). Publicado a su pedido.
- 17/12, ajustes (pedido de Ivanna): México sin «solo saludo»; PortMiami visible en todas las fechas; 10 ene precisa la cena con Xi en Miami. La tarjeta de US$ 24.900M queda sin cambios, pendiente de su decisión.
- 17/12: Ivanna definió el texto de la tarjeta de US$ 24.900M (programa financiero, con rango de otras estimaciones). Pendiente cerrado.
- 17/12: texto final de la tarjeta de US$ 24.900M, elegido por Ivanna (reemplaza al del rango).
- 17/12: fuentes del pie de corrida (pedido de Ivanna).

## 17/12/2026 — Adenda V7: acreditación periodística permanente (decisión de Ivanna)

- Se admite publicación de encuestas difundidas por medios periodísticos identificables aun sin PDF original, en período electoral y fuera de él. No es una excepción de un lote; sustituye cualquier instrucción anterior que excluya por la sola falta del original. Fuente secundaria: comparabilidad MEDIA como máximo; registrar URL, medio, fecha de difusión, consultora/producto, ola, mes nominal y año explícitamente identificados, indicador, categoría, valor/unidad y evidencia metodológica suficiente. No inferir mes a partir de campo o difusión. Mantener controles de continuidad de tres olas equivalentes para series IMG/GESTION, condiciones de pares, reservas y exclusión de contradicciones no resueltas. Conservar procedencia; al obtener original, mejorar la misma observación sin duplicar.
- GPT y Claude pueden reutilizar acreditación documental de la otra parte, indicando quién verificó qué, sin exigir acceso doble ni afirmar inspección directa inexistente. La decisión amplía la vía de acreditación, no autoriza escrituras, cambio técnico, fusión o despliegue ni certifica elegibilidad de las cinco altas del 17/12.
- Se armonizan reglas, circuito, hoja de ruta, bitácora y referencia en README en una rama documental; se conserva el estado previo como antecedente. Implementación y pruebas de filtros de evidencia pendientes de lote técnico autorizado. Las instrucciones privadas de Project Claude/GPT deben incorporar esta adenda; no se afirma modificación directa de esos espacios. Sin cambios en maestros, extractos, JSON, mapping, código, diseño o workflows. No fusionar sin autorización. Usar el marcador [skip netlify] para reducir builds innecesarios, en coherencia con el control versionado; no se certifica configuración externa de Netlify.

## 17/12/2026 — Candidato de integración del lote Claude → GPT

**Autorización:** Ivanna autorizó extractos, mapping, generadores, JSON y pruebas, en rama independiente; no fusionar ni publicar en producción. Main de referencia: `519059208719237f7168e5087cff4ffb963be87d`. N1 502 / N2 2677, verificadas en solo lectura. El extracto de auditoría conserva IDs crudos, alias de ola e indicador, resultado, procedencia, universo literal y estado; no sustituye N1/N2.

- Proyección: diciembre, gestión positiva 37,4 / negativa 57,2 e imagen 37,8 / 57,5, fuente Diario Junio, MEDIA. Octubre se traza a N2 2525, no 2478; no se completa NS por diferencia. Gestión se identifica por escala y serie acreditadas por Claude; no se inventa enunciado literal.
- ESPOP: se normalizan familias de identificadores en el candidato; se incorporan las olas septiembre–diciembre. **Excepción específica aprobada por Ivanna:** aceptar continuidad de noviembre con ficha aportada por Ivanna (18+ conectados a internet, estratificación y ponderación), no contrastada contra PDF según N1 488/N2 2526–2529. Nota oficial UdeSA como fuente secundaria MEDIA; no habilita pares de noviembre ni cambios que la salteen. Diciembre primario ALTA, error de plantilla resuelto por Ivanna.
- Isasi: gestión septiembre 43/49 (MEDIA), continuidad julio–septiembre **autorizada expresamente por Ivanna con nota de universo por edad no informado**; no se habilita par de septiembre. No se añade imagen septiembre por identidad de ola no acreditada.
- Giacobbe noviembre: informe original entregado por Ivanna, verificación visual de ficha p.6: área Argentina, cuotas, 2500 casos, móvil y ±2%; no especifica población objetivo. Se conserva la acreditación de cifras y fuente primaria; nuevo punto longitudinal pendiente de decisión explícita sobre universo.
- Haime: octubre faltante; no habilitado en series ni variación mensual. IDs de voto conservados como traza, no abre serie. Zuban diciembre e Isasi mayo siguen excluidos. DC noviembre conserva cortes descriptivos aislados, con nota de cambio de escala y no continuidad; informe anual no es una nueva ola.
- Validación del lote: tres olas consecutivas por serie incluida, alta secundaria rotulada MEDIA, excepción explícita y localizada, identificación de mes, duplicado 2478 bloqueado en series/evolución/pares y universo no acreditado excluido de pares. Se elimina del cálculo de cambios el salto de meses. No se promueve el candidato P2 completo ni se certifica la totalidad de históricos heredados.
- Resultado local antes/después: 798 → 817 valores trazados; pares 73 → 70 y cambios 39 → 35. Se añaden siete pares válidos (Proyección octubre favorable y diciembre favorable/desfavorable; ESPOP septiembre y diciembre favorable/desfavorable). Se excluyen diez históricos por universo no acreditado (Analogías noviembre, Equipo Mide mayo/junio/agosto/septiembre; ambos paneles). No cambian IPC Nación/CABA, voto, escucha social, economía percibida ni agenda. GAP/semáforo y ejes se recalculan únicamente como dependencias de imagen/gestión.
- Build local completo, 20 pruebas Radar (15 previas + 5 del lote), 8 pruebas de indicadores incrementales, controles de cifras, normalización, sintaxis y Monitor LEG pasan. Render local con Chromium no disponible en el entorno; revisar Deploy Preview antes de autorizar producción.
- Netlify consultado en modo lectura: producción publicada desde main, commit 0bb07e9; PR previos generaron previews separados. GitHub Pages publica exclusivamente en main fuera de PR. No se modifican workflows o ajustes de Netlify. El PR de este candidato no se fusiona.


### 17/12/2026 — Precontrol de la unificación de 389 IDs (sin despliegue)
- Autorización expresa de Ivanna: control técnico de duplicados, actualización del diccionario y cambio de esquema N2. Se relevaron las 2.676 observaciones, filas 2–2677. Las marcas vigentes son 33 confirmadas (incluida 382→1579, omitida en el inventario previo) y 7 posibles. Los 2.636 restantes quedan sin marca de duplicado; ello no certifica comparabilidad ni elegibilidad.
- Escritura acotada a AF:AH de nivel2_indicadores: estado_fila, duplicado_de, id_registro; relectura exacta de las 2.677 filas incluyendo encabezado, sin divergencias. Las columnas A, N:R, AD:AE se releen sin cambios. No se renombró ningún id_informe ni se escribió en N1; Claude conserva su responsabilidad.
- Filtro compartido aplicable a Radar, Pares, CABA y controles de normalización. Sustituida en mapping una referencia residual de Pulso fila 2377 por principal 1950. Los posibles no son duplicados confirmados; no generan pares nuevos por selección automática.
- Diccionario: 14 grupos / 13 prefijos canónicos; ESPOP y ATLASINT conservan las grafías acordadas y hacen conciliar los 389 cambios exactos en N2. Sufijos UDESA y GIACOBBE convergen en IDs de pregunta normalizados sin sobrescribir originales. QSocial, QMonitor, Pulso Consumo y Proyección julio embebido no se unifican con otros productos/olas.
- Precontrol aislado sobre el candidato PR #125, sin actualizar su rama remota y sin abrir Deploy Preview. La regeneración definitiva y la revisión transversal quedan para después de la escritura/relectura de Claude.


## 18/12/2026 — Cierre documental M&F y precontrol del candidato (local, sin despliegue)
- Relectura N1 502/N2 2677; 2.624 ok, 45 duplicados confirmados, 7 posibles. Claude conserva como principales 1015–1025 (Isasi julio agenda) y 1948 (Pulso noviembre); excluye 306–316 y 2376. Renombres de 15 filas cotejados: `_1000DIAS`, `_COMUNICACIONGOBLOCAL`, `_FUTBOL`.
- Delegación excepcional de Ivanna: GPT mejoró exclusivamente N1 320 y N2 1205/1576/1577 con el original M&F septiembre (Drive `10tkEAW3L4rKm2L9r02f6kQMDlrs8h1EG`, portada p. 1, gestión p. 11, ficha p. 25); 36,6/58,1/5,3 sin cambio de cifras, fuente primaria ALTA, 2.600 efectivos/2.200 ponderados, universo 16–75 años, campo 14–28/9. Secundarias conservadas como respaldo, publicación original no informada; la fecha secundaria 12/10 quedó en antecedentes. Se eliminan autorreferencias de anterior comparable. Malvinas independiente. Escrituras y estados releídos; sin altas/borrados. No repetir.
- Diccionario corregido según prefijos efectivos de N2; 13 prefijos para 14 grupos. Se preservan los sufijos y productos independientes; D’Alessio 1551–1553 comparten documento pero no mes medido (mayo, junio, julio, acreditación expresa anterior, N1 175 p. 30).
- Precontrol §4 aplicado a la lectura completa actual: 14 grupos de clave repetida en estado ok; 1 resuelto por períodos retrospectivos acreditados; 13 pendientes de clasificación documental, no necesariamente duplicados. El guard falla cerrado hasta recibir un extracto completo y estados del mismo corte sin colisiones irresueltas. Ocho pruebas unitarias selectivas pasan; no se ejecutó un build del sitio ni se regeneraron extractos/JSON.
- PR #110 ya fusionado según GitHub; #125 permanece abierto de la verificación previa. El candidato es preparación local y no certificar producción; no actualizar el PR hasta tener cierre documental consolidado. Netlify última publicación comprobada 17/12; no se verificó el interruptor de builds.


### 18/12/2026 — cierre de colisiones y QMonitor (transferencia Claude)
- Decisión de Ivanna: agregar `anio` y `mes` del dato a la clave §4, no usar el mes del ID del documento; QMonitor mes nominal = publicación. Secundaria sin publicación documentada conserva el mes registrado no acreditado. Mantener criterio §8.
- Lectura directa N2, versión 2026-12-18T17:44:23.399Z: 2.676 filas, 2.618 ok, 45 duplicado_confirmado, 13 posible_duplicado. N2 2329–2334 verificadas como posibles, referencian 2487–2492; no alterar sus valores, mes o ID. La puerta técnica ampliada devuelve cero grupos; quedan otras reservas de trazabilidad/eligibilidad ajenas a colisiones.
- Se sincronizaron AF:AH, proyección de identidades, reglas, diccionario y mapping locales. Detectado un camino histórico independiente de QMonitor que omitía AF:AH y tenía asignaciones de fila incorrectas: se reemplaza por lectura de N2 vía mapping, aplicando estado y coherencia de identidad. Se preservan los diez antecedentes previamente publicados (2319–2328) con marca de mes registrado no acreditado; no se incorporan como serie nominal. Fuentes primarias 2487–2492, 2466–2471, 1189/1190 y 1359/1360 conservan períodos N2. Febrero y junio sin puntos imputados.
- Reservas: fuentes 2319–2334 sin URL/fecha/archivo; campo vacío 2472–2475 (N1 248 lo contiene); imagen Isasi septiembre sin acreditar; enlaces Entérate/Misiones Online pendientes; Claude debe cerrar lectura de IDs retenidos. No reabrir la auditoría documental de los 13 grupos. Sin regenerar JSON de producto, sin push, PR ni despliegue en este paso.

### 18/12/2026 — cierre de identidades retenidas e integración final (candidato)
- Delegación excepcional de Ivanna: GPT releyó las 15 filas N2 delegadas a Claude, sin escribir maestros. N2 1551: `DALESSIOIROLBERENSZTEIN_2026_08_NAC_1000DIAS`, N1 175 (períodos 5–7 en 1551–1553); N2 427–432: `PROYECCION_2026_09_NAC_COMUNICACIONGOBLOCAL`, N1 176; N2 1316–1323: `PULSORESEARCH_2026_10_NAC_FUTBOL`, N1 352. Las 15 están ok, IDs permanentes intactos, documentos distintos de los tracking regulares. En 1316, 1317 y 1322 el file_id individual está vacío; N1 acredita el documento de las ocho filas, mantener reserva y no imputar celdas.
- Relectura del maestro N2 (versión 17:44:24.685Z) concilia exactamente identidades/estados del cierre. Se actualizaron IDs originales y períodos en extractos, sin sobrescribir correcciones históricas documentadas ni valores. M&F septiembre 1205, 1576/1577: primaria, mes 9, no duplicar en octubre; sin certificar continuidad. Giacobbe nov 2645/2646 se incorpora con nota de universo específico no informado según cierre Claude; no habilita pares. No se admiten Isasi imagen septiembre, Haime ni Zuban diciembre por reservas de identidad/continuidad.
- Fuentes periodísticas verificadas en 18/12: Zuban diciembre [Misiones Online](https://misionesonline.net/2026/12/09/encuesta-que-evalua-la-gestion-de-milei/) confirma mes, campo, muestra y 35,1/63,8/1,1; [iProfesional](https://www.iprofesional.com/politica/471671-milei-perdio-118-puntos-de-aprobacion-y-kicillof-lo-supera-en-imagen) confirma aprobación/desaprobación. Isasi septiembre [Qué Pasa Ciudad](https://quepasaciudad.com.ar/los-bajos-salarios-se-consolidaron-como-la-mayor-preocupacion-de-los-argentinos-y-desplazaron-a-la-inflacion-en-la-agenda-publica/) y [El Bernabé](https://elbernabe.com/economia-y-negocios/encuesta-bajos-salarios-y-morosidad-lideran-las-preocupaciones-en-argentina) confirman 43/49/8; Entérate Noticias citado por El Bernabé, acceso directo bloqueado. No acreditar identidad de imagen septiembre. Propuesta de actualización documental de N1 497/498, no escritura en Drive.
- JSON generado reproduciblemente y build local validado. QMonitor conserva los antecedentes disponibles y excluye los seis posibles duplicados. Control anterior y nuevo: pares 70, cambios 35; este cierre no certifica comparabilidad de históricos heredados ni reemplaza revisión visual. Un solo PR existente #125, sin fusión ni autorización de producción.

### 18/12/2026 — QMonitor: reconstrucción de la evaluación económica (candidato autorizado)
- Cierre Claude 18/12, relectura N1 436 y N2 2319–2334, 2702–2703. Identidades y AF:AH completos del corte 19:12:34Z (2.702 observaciones; 2.644 ok, 45 confirmadas y 13 posibles). Sin escritura de maestros; no se integran al producto otras altas del corte. N1 436 acredita ficha, junio y fuente; porcentajes de p.74 verificados visualmente por GPT (no por Claude).
- N2 2319–2328: mismos valores; períodos oct/nov/dic-25 y ene/feb-26. Dic-25 por difusión con reserva de identidad indirecta; ene-26 asignado por excepción de Ivanna, publicación sin acreditación; rótulos † y * con nota visible y trazo discontinuo en torno a enero. No convertir la excepción en regla. Jun-26 nuevos 18/41 desde 2702/2703 (MEDIA). N2 2329–2334 siguen excluidas. Los restantes cortes conservan valores y fechas publicados.
- Alcance: extractos, mapping específico, generador QMonitor, nota/gráfico, JSON generado y pruebas. Sin fusión ni producción. No cambiar diseño ni módulos ajenos. El gráfico pasa de dos huecos a 14 pares de valores (uno excepcional, uno con reserva), no afirmar 14 meses nominales acreditados.

### 18/12/2026 — corrección localizada Isasi-Burdman y navegación de Imagen y gestión

- Se corrige la vista cruzada de imagen negativa de junio (44%, N2 297), reutilizando las cuatro series canónicas en el intervalo junio–agosto. Las reservas de mayo y septiembre no se cambian; sin alta de observaciones ni modificación de maestros, pares o trazabilidad.
- La pestaña incorpora accesos directos a imagen positiva/negativa, gestión, Isasi-Burdman, variaciones, comparaciones, hallazgos y fuentes; rótulos distinguen dimensiones y eliminan señales generales no sustentadas. La serie de imagen incluida en el gráfico seleccionado queda explícita. Se sincroniza el dato de junio de la tabla histórica de monitor_ar.html.
- Generación reproducible y 28 pruebas del Radar verificadas localmente; revisión visual y publicación sujetas al PR y su Deploy Preview.

### 19/12/2026 — integración y revisión transversal local, sin despliegue
- Transferencia Claude: N1 513, N2 2771 (2770 datos: 2712 ok, 45 confirmados, 13 posibles), control completo sin colisiones. Mantener ventana longitudinal pública mayo–diciembre 2026 por instrucción de Ivanna: no exhibir los nuevos antecedentes Isasi anteriores a mayo.
- Isasi-Burdman: completar imagen y gestión mayo–septiembre; pares de esas cinco olas y cambios solo entre meses contiguos. Pulso octubre–diciembre; Zuban gestión diciembre por excepción expresa, imagen diciembre exclusivamente como par y no serie longitudinal. Fuentes y reservas del cierre conservadas. No se reescriben N1/N2.
- Preocupaciones: Proyección diciembre, tres valores disponibles (N2 2733–2735), no ranking exhaustivo; noviembre queda en histórico. GAP actualiza lecturas CONV sin equiparar capas; desempleo conserva noviembre al no haber dato de diciembre. Semáforo separa avance parcial de diciembre y referencia de noviembre, no calcula movimientos de imagen/gestión saltando meses. Balotaje Proyección diciembre (41,3/41,5), sin afirmar significación. Conversación digital: conteo calculado desde catálogo, no indicador de opinión. Corte general 19/12.
- Pendientes: altas sin mes nominal e identidad Tendencias permanecen fuera del producto; conservar reservas de Claude. Revisión visual y única vista previa pendientes. No push, PR adicional, fusión ni publicación.

### 19/12/2026 — revisión de Intención de voto (candidato local)
- Reorganización de la presentación a partir del EVOL generado: tarjetas por consultora y pregunta, primero última medición disponible, tabla de evolución cuando hay más de un corte. Primera vuelta, balotaje, espacios y escenarios específicos separados; no se calcula promedio, diferencia nueva ni significado estadístico. Se mantienen Explanans diciembre con evidencia BAJA, Proyección diciembre secundaria MEDIA, y reservas de QMonitor por cambio de composición y de Opinaia por verificación visual pendiente.
- Voto por espacio y oficialismo/oposición mantienen noviembre; las altas de candidato/balotaje de diciembre no acreditan el voto por espacio del mes. CONS y hallazgo de Zuban octubre permanecen en histórico desplegable; se retiran las tarjetas Synopsis obsoletas de la portada. PASO y señales SL son contextos separados. Tabla de variaciones de imagen/gestión retorna a su pestaña, y el cuadro electoral Isasi agosto pasa a Voto. Sin modificaciones de N1/N2, mapping ni JSON para esta revisión.
- Validación por sintaxis JS, pruebas unitarias y render aislado del componente a partir del JSON. Chromium del ejecutor no puede lanzar su binario; queda pendiente comprobar apariencia final en navegador. No push, PR adicional, fusión ni publicación.

### 19/12/2026 — nuevo eje superior 2027 (autorizado por Ivanna)
- Candidato local: acceso 2027, panoramas Diputados/Senado, barras de bancas que permanecen/renuevan, comparación neta de bloques con corte base, filtros territoriales, mapas Georef/IGN y vínculo a Voto. No predice resultados ni suma cámaras.
- Consulta directa de los dos endpoints ArgentinaDatos (19/12/2026): 1.458 registros históricos de Diputados y 1.378 de Senado; filtro por mandato/ejercicio vigente devuelve 257 y 72, sin IDs repetidos. Corte reproducible separado del radar N1/N2: `data/congreso_2027.json`; datos personales no necesarios excluidos (contacto, fotos). Actualización HTTPS al abrir módulo o botón, validación de cobertura/identidad/renovación y conservación del corte base ante error; no genera despliegue.
- Diputados: 130 vencimientos 2027, 127 permanecen. Senado: API informa 23 vencimientos según fecha; Tucumán Juan Luis Manzur id 576 termina erróneamente en 2029 según API; documento oficial Senado 2023 acredita reemplazo de Yedlin. Para renovación se utiliza cohorte de ocho distritos (24 bancas); se conserva finApi y nota individual; otros desajustes bloquean actualización. Proyección/resultado electoral y cronograma no incluidos todavía.
- Fuentes: https://api.argentinadatos.com/v1/diputados/diputados ; https://api.argentinadatos.com/v1/senado/senadores ; https://www.hcdn.gob.ar/diputados/ ; https://oear.cippec.org/ ; https://www.senado.gob.ar/bundles/senadoadministrativo/pdf/informes/2023/1%20INFORME%20COMPLETO%202023.pdf#page=8 ; https://apis.datos.gob.ar/georef/api/v2.0/provincias.geojson (mapa recortado para lectura electoral).
- Sin escritura de maestros, sin push/PR adicional, sin producción. El candidato técnico no equivale a preview desplegado.

### 19/12/2026 — cierre CABA, lote 18:30 (Claude → GPT)
- Relectura directa de N2 en solo lectura, versión 2026-12-19T21:25:52.183Z: 2.813 registros, 2.755 ok, 45 duplicados confirmados, 13 posibles. IDs permanentes únicos y 0 colisiones de clave en toda la base; se concilia la ampliación de las proyecciones N2 (43 filas 2772–2814). N1 514 y resolución de duplicados documentales 396/421/424 se toman del cierre de Claude; sin repetir extracción ni escribir maestros.
- CABA: archivo histórico del preview #127 conservado. `scripts/build_caba_update.py` genera la extensión de `data/caba_data.json` a partir de `data/bases/nivel2_extracto_caba.tsv` (56 filas de DC/Aresco), conciliada con proyecciones de identidades y AF:AH. 12 dirigentes con imagen positiva/negativa de DC nov, ocho outsiders con tres categorías, balance publicado de Milei y dos categorías de Aresco jul. Las 43 nuevas filas tienen representación puntual con trazabilidad. No mostrar delta sep–nov de imagen, ni comparabilidad ALTA: octubre ausente, no elegible. Septiembre preservado como antecedente separado. No exponer balance Villarruel en disputa. Aresco: reserva por denominación, fuente secundaria, medición aislada. No se mezcla potencial electoral de outsiders con intención de voto a Jefatura. IPCBA de contexto actualizado a noviembre desde radar vigente. CB sept 46,9 ratificado por Claude; muestra 1.115, ±2,9; no crear CB longitudinal aún.
- Pendientes transferidos: Survei (17 observaciones de dos láminas, publicación Sección Ciudad 28/11, 440 casos, 13–18/11); Explanans original 13FnQgf3ccZsNpdITP2wKpGhJ_KKuCEDq leído por GPT: aperturas CABA impresas pp.5/12/17/23/26/31/34/37, 7% de composición muestral nacional; no inferir n o margen territorial. Ficha Aresco: notas de El Tribuno Nacional y La Ochava informan 900 CATI + 1.100 online, derivar a Claude, original no localizado. No integrar estos pendientes antes de su cierre documental.
- Controles: 41 pruebas Python (incluye nuevas CABA y preservación de base nacional) + Congreso JS + sintaxis JS. Sin publicación, push ni nuevo Deploy Preview; revisión visual pendiente.

### 19/12/2026 — CABA, lote 18:55 (Claude → GPT)
- Relectura directa de N2 2813–2853: 39 nuevas filas Explanans CABA, sin modificación de maestros. Identidades y AF:AH ampliadas y conciliadas: 2.852 datos, 2.794 ok, 45 confirmados, 13 posibles, 0 colisiones, 2.852 IDs únicos. N1 514, conteo Explanans 69 y ficha Aresco según Claude.
- CABA: generación desde extracto dedicado, 39 valores en ocho bloques con referencias N2 y láminas. Diciembre visible en la cobertura. Apertura de encuesta nacional (7% de composición; n y margen CABA no informados), MEDIA, no serie ni encuesta independiente. Gestión nacional (no porteña), bolsillo, crisis y escenarios presidenciales 2027 separados de Jefatura; nota promedio en escala 1–10, no porcentaje. No alteración de radar nacional. Aresco: ficha mixta 900 CATI + 1.100 online, mantiene reserva de denominación y ausencia del original.
- Survei: descargadas y guardadas las dos láminas originales publicadas por Sección Ciudad (candidatos y espacios), para transferencia a Claude. Sin altas técnicas hasta cierre documental. CB Global PDFs, original Aresco y discrepancia Villarruel pendientes.
- 42 pruebas Python, controles Congreso JS, sintaxis JS y control integral de colisiones locales aprobados. Apariencia final pendiente de revisión; no push, nuevo PR, vista previa ni producción.

### 19/12/2026 — cierre final CABA (Claude → GPT)
- Cierre autorizado: N1 515, N2 última fila 2870; 2.869 observaciones (2.811 ok, 45 duplicados confirmados, 13 posibles). Relectura en solo lectura de N2 2854–2870 y L2789:L2812; conciliación de proyecciones locales de identidades y AF:AH, cero colisiones e IDs únicos. No se escriben maestros ni se repite la auditoría documental de Claude.
- Survei noviembre: se integran las 17 observaciones de dos escenarios (10 candidatos, 7 espacios) desde el extracto CABA; ambos suman 100 de forma independiente. Fuente secundaria Sección Ciudad 28/11; 440 casos; campo 13–18/11; margen, universo y técnica no informados. Comparabilidad MEDIA, sin original ni serie. Gráficos separados, sin agregación, derivación ni comparación con DC. Cobertura de noviembre y trazabilidad por escenario.
- DC outsiders: tema corregido a «Política y elecciones» en proyección local y JSON, sin modificar valores. Explanans y Aresco preservan reservas; sin nuevas series elegibles. Nacional y Monitor LEG no se modifican en este lote.
- 43 pruebas Python, controles Congreso JS, render aislado CABA, sintaxis JS y control integral de claves/estados aprobados. Queda pendiente validación visual efectiva. Sin push, PR nuevo, Deploy Preview ni producción; pendiente consolidar en una única vista previa.
- Reservas y pendientes: originales CB Global, original Aresco (no localizado), balance Villarruel, cruce Isasi/Pulso/Zuban a cargo de Claude; publicación exclusivamente con «Publicá».

### 19/12/2026 — consolidación única PR #127
- Por instrucción expresa de Ivanna, se acumulan en la rama existente las actualizaciones nacional, CABA, apertura superior 2027 y Monitor LEG; no se abre otra PR ni se fusiona. Excepción operativa a separar cambios visuales y de datos: conservar créditos de Netlify.
- Monitor LEG: se preserva archivo; paquete fiscal 7019–7022 publicado 16/12/2026, separado de sanciones del 10/12 sin publicación acreditada y dobles lecturas aún pendientes. Fuentes oficiales de la Legislatura y Juristeca diferenciadas de prensa. Agenda pasada y próxima separadas. Se conserva identidad visual de Monitor AR, tema y navegación.
- En la pantalla principal, C-P Consultora deja de tener tarjetas; conserva datos en Fuentes y notas, sin comparaciones incompatibles. Se corrige y precisa el texto de Isasi de agosto con dato validado.
- Se comprueba que el build público incluya el módulo 2027, su JS y los dos JSON, y que la regeneración CABA preserve el histórico y la extensión más reciente. 63 pruebas Python completas, 9 de inflación, build y controles JS pasaron localmente. Navegador local no disponible (binario Chromium ausente); revisión visual efectiva en Deploy Preview pendiente. No se modifican maestros N1/N2. Producción exclusivamente con «Publicá».

### 19/12/2026 — ronda de revisión visual e indicadores API en la PR #127
- Pedido de Ivanna: un solo ciclo de revisión del preview. En los nueve paneles principales de Monitor AR (incluidos CABA y 2027), botón final «↑ Volver arriba» sin alterar el hash; movimiento reducido respetado. En LEG se preservan los enlaces por sección y se agregan en resumen y archivo; selector ◐ compacto con la preferencia compartida mar-theme. Cambio exclusivamente visual del LEG; se actualiza la huella CSS sin alterar el contenido legislativo.
- Controles pequeños ↻ Actualizar API, con estado de consulta, hora ART cuando existe, deshabilitación y aviso de error. La consulta se realiza del lado del cliente, no dispara generación/deploy.
- Presidencia al pie de Economía y confianza: ICG mensual UTDT vía ArgentinaDatos, 301 observaciones verificadas directamente (noviembre 2001–noviembre 2026; último 2,035244). Dos modalidades: temporal con bandas de mandato y por primer mes calendario completo. Fuente secundaria de API, separada de series del radar; no se reemplazan cifras maestras ni se promedian datos. Mes de transición sin asignación a un mandato; Néstor Kirchner 2003 se conserva como una gestión continua, los dos mandatos de Cristina Fernández permanecen separados.
- Gobierno: resultado primario y financiero del SPN no financiero (IMIG base caja), 34 observaciones verificadas directamente desde diciembre 2023 hasta septiembre 2026. API oficial Series de Tiempo (datos.gob.ar); identificadores 452.3_RESULTADO_RIO_0_M_18_54 y 452.3_RESULTADO_ERO_0_M_20_25. Valores nominales en millones de pesos convertidos a escala de billones solo en el eje. No es el presupuesto ni la ejecución de CABA. Sin duplicar composición del Congreso (ya incluida en 2027), listado histórico presidencial ni otros cuadros fuera del alcance.
- Respaldo versionado en data/indicadores_api.json, consulta 19/12; scripts/indicadores_api.js valida identidad, período, duplicados, cobertura, unidad fiscal y escala del ICG antes de sustituir el último corte; conserva el respaldo si falla la red. Fuentes: https://api.argentinadatos.com/v1/politica/indices/confianza-gobierno ; https://api.argentinadatos.com/v1/presidentes ; https://apis.datos.gob.ar/series/api/series/?ids=452.3_RESULTADO_RIO_0_M_18_54,452.3_RESULTADO_ERO_0_M_20_25&start_date=2023-12&limit=100 . Proyecciones y N1/N2 intactas. Pruebas completas y empaquetado aprobados; publicación en producción únicamente con «Publicá».

### 21/12/2026 — lenguaje de interfaz en consultas de datos
- Pedido de Ivanna: reemplazar «API consultada el» por «Corte al» y retirar «API» de los rótulos y títulos públicos. Se unifican los tres controles de actualización como «Actualizar datos» (Congreso 2027, Gobierno y Presidencia), los textos de estado y los nombres de enlaces de fuentes; se preservan las reservas de respaldo y último dato disponible.
- Revisión de todos los HTML públicos, los dos JS de consulta y los JSON publicados por build_site.sh. Endpoints, fuentes, reglas de validación, cifras, generadores y N1/N2 sin cambios. Sin modificación del módulo G20 ni de LEG. Producción únicamente con «Publicá».
- Control previo: 7 páginas HTML, 7 JSON públicos y 2 JS; revisión específica de títulos, botones, atributos de ayuda, enlaces, notas y estados. La sigla solo subsiste en direcciones, variables, clases e identificadores técnicos. 51 aserciones de los dos controles JS ejecutadas sobre el candidato en un entorno aislado; sintaxis y conservación exacta de URL verificadas. Validación del build y revisión visual pendientes del PR.

### 21/12/2026 — G20: coyuntura internacional informativa y consolidación PR #130
- Ivanna solicita actualización y publicación del lote. G20 se reorienta a hechos y fechas: retirados radar CABA, tarjeta de riesgo Mercosur y enlaces/etiquetas de impacto local no acreditado. Se preserva PortMiami como hecho institucional con reserva de participación porteña no documentada; Doral y los gráficos financieros existentes se conservan. «Qué mirar» separa calendario financiero y agenda internacional. Datos generales al 17/12, corrección/control 21/12, próximo control 24/12.
- Pago a bonistas: fecha contractual 9/1/2027 (sábado), pago previsto lunes 11/1 (Ámbito 1/12); US$ 4.370M (Infobae 14/12) o US$ 4.400M (Ámbito); Ámbito incluye US$ 350M de organismos para enero total US$ 4.750M. BCR Informativo Semanal 11/12, pág. 27: US$ 5.189M nominales según perfil del Tesoro al 30/6/2026. Se distinguen cortes y acreditaciones, sin sumar partidas entre estimaciones. Se conserva la cifra anual original autorizada de US$ 24.900M como estimación, no como saldo cerrado.
- Fuentes añadidas: https://www.ambito.com/economia/el-desafio-los-vencimientos-deuda-cuantos-dolares-tendra-que-conseguir-el-gobierno-mes-mes-2027-n6351216 ; https://infobae-infobae-prod.web.arc-cdn.net/economia/2026/12/14/el-gobierno-apura-una-ingenieria-financiera-para-adelantar-fondos-de-caf-y-fonplata-que-son-clave-para-el-pago-de-deuda-de-enero/ ; https://www.bcr.com.ar/es/print/pdf/node/120660#page=27 ; https://www.gov.uk/government/news/manchester-to-host-world-leaders-at-the-2027-g20-summit . Se cotejan sedes futuras en Declaración de Doral, y organización de PortMiami en AS/COA. No se releva nuevamente cada hecho del corte 17/12: se mantiene lo ya acreditado.
- Se incorpora G20 al chequeo de sintaxis del build. No se modifican maestros, cifras del radar, LEG ni fuentes originales. Sin PR adicional; lote consolidado #130. Previamente se verificó en navegador el uso de «Corte al» y «Actualizar datos» en Congreso 2027, fiscal e ICG, además de los controles JS y del primer build del PR. Publicación autorizada expresamente el 21/12, sujeta a comprobación del candidato final y posterior control en producción.

### 21/12/2026 — candidato técnico de cinta de titulares
- Ivanna solicita probar una única cinta de actualidad en la portada de Monitor AR, sin cinta de mercados. Lote experimental independiente; no autoriza producción. Fuentes piloto: canales de política y economía de Clarín (https://www.clarin.com/rss.html) y Ámbito (https://www.ambito.com/contenidos/rss.html). Referencias de uso de Clarín: https://www.clarin.com/filer/RSS/terminos_condiciones.html. No se consulta ni extrae BondTerminal.
- Función Netlify con consulta bajo demanda, caché CDN de 15 minutos y actualización del cliente cada 15 minutos si la página está abierta. Enlaces originales, fecha de publicación con zona explícita, orden reciente primero, deduplicación de enlaces o títulos exactos normalizados, sin inferir fechas. Piloto limitado a 72 horas, 8 artículos por medio y 16 en total. La cinta distingue una consulta parcial o copia conservada de los datos actualizados; no inventa titulares ante una falla. La página de GitHub Pages no ejecuta la función y omite la cinta.
- Se mantiene separado de N1/N2, mapping, generadores, JSON de encuestas, LEG y G20. Se agregan pruebas de parser RSS, fechas, enlaces admitidos, duplicados y fallas. Pruebas locales sobre ejemplos sintéticos y sintaxis JS superadas; quedan pendientes la ejecución de CI y comprobación de los RSS en el Deploy Preview. No fusionar sin autorización expresa.

## 22/12/2026 — Navegación y titulares: lote incremental

- Se incorporan al candidato existente PR #133, conservando íntegros los cambios de Encuestas y redes de Claude, los rótulos de navegación «Legis» y «G20 | WEF» sin cambiar sus destinos.
- Para Ámbito se conserva el par de canales temáticos y se suma el RSS general oficial https://www.ambito.com/rss/pages/ultimas-noticias.xml; se filtran estrictamente rutas de política y economía, sin mercados. Se informa el estado individual del canal; los límites, deduplicación y caché de la cinta se conservan.
- Se identifican seis canales candidatos (Infobae política/economía, La Nación política/economía/general y elDiarioAR general). Diagnóstico manual independiente, limitado a disponibilidad y número de titulares recientes admisibles; no devuelve ni muestra sus titulares ni enlaces de artículos. La autorización específica de redistribución no está acreditada, por lo que permanecen fuera de la cinta y de la consulta periódica. Referencias: https://www.infobae.com/terminos-y-condiciones/ y https://www.eldiarioar.com/terminos-y-condiciones/. La accesibilidad desde Netlify se verifica mediante el endpoint de diagnóstico.
- No se intervienen N1/N2, mapping, generadores ni JSON de encuestas en este incremento. No fusionar ni publicar sin autorización expresa de Ivanna.

## 22/12/2026 — Corte de datos integrado en el mismo PR #133

- Transferencia Claude → GPT del 22/12 cotejada en solo lectura con Drive: N1 hasta 518; N2 hasta 2891. Se reutiliza el cierre documental de Claude. Última detección de originales: 21/12, no se afirma un nuevo relevamiento.
- Se actualiza corte general al 22/12. Las fechas específicas de CABA y conversación digital se conservan en 19/12 porque no reciben nuevos datos en este incremento.
- ICC noviembre: ficha N1 516 y seis filas N2 2547–2552 acreditadas. Se actualiza jurisdicción 2548–2550 en el extracto íntegro de identidades; valores sin cambio. Las cuatro asignaciones de nivel general/regionales pasan de fuente complementaria a N2 y las dos subseries se completan con N2. Se conservan las fuentes complementarias como antecedentes de difusión. No se acredita ICC diciembre.
- Zuban Córdoba PBA: N1 517 y N2 2871–2891, 21 observaciones primarias (id_informe ZUBANCORDOBA_2026_12_PBA). Medición puntual separada en Intención de voto, con voto a gobernador por espacio, gestión e imagen independientes. No entra en las series de alcance nacional ni en PARES; comparabilidad BAJA, primera ola, sin variaciones ni fecha de publicación inferida.
- N1 310/356/369: márgenes de error cotejados y registrados en extracto documental; N1 518 (Pulsar UBA, TEM, sin mes nominal, X=0) no genera cifras públicas. No se incorporan preguntas no cargadas por Claude.
- Se conserva reserva Zuban nacional N2 2654 y todo el trabajo previo del PR #133. Sin escrituras en N1/N2, sin nuevas series longitudinales ni publicación.
- Validación técnica local: baseline del PR reproducido byte a byte; 2.890 filas N2, 0 colisiones entre ok y 0 IDs permanentes repetidos; 30 pruebas Radar y 10 de colisiones aprobadas; control de cifras e indicadores y sintaxis JS correctos. Regeneración: 869 trazas (21 puntuales PBA); valores de series nacionales, pares, voto nacional, GAP, SL y semáforo idénticos al candidato previo.
- Diagnóstico RSS del 22/12, 12:41 ART: Clarín 2/2; Ámbito 0/3 (HTTP 403); Infobae 2/2, La Nación 3/3, elDiarioAR 1/1 técnicamente operativos, pendientes de acreditar condiciones para redistribución; sin publicar sus titulares.
- El primer build remoto del corte 22/12 detectó dos pruebas desactualizadas (conteo fijo del corte CABA 19/12 y analizador de contenedores de voto). Se preserva la prueba del prefijo histórico y se contrasta el registro íntegro contra AF:AH; el bloque PBA usa una región interna, con prueba explícita del render de 21 valores y de no mezcla en tarjetas nacionales. El primer intento no desplegó la actualización en producción.
- Reejecución local de todos los pasos de scripts/build_site.sh: 10 pruebas de colisiones, 30 Radar, 16 históricas del 19/12, 8 incrementales; cuatro suites Node, control LEG/CABA, cifras, indicadores y sintaxis de las seis páginas; generación de _site y aplicación del snapshot incremental correctas. Se realiza un único reintento de preview en el mismo PR.

## Candidato consolidado 27/12/2026
- Base GitHub `d62ed825`; PR #134 cerrado. Transferencia documental Claude 27/12: N1 527, N2 3133. Relectura de N1 522–527 y toda N2 en solo lectura: 3.132 observaciones, 3.074 ok, 45 duplicados confirmados y 13 posibles; 0 colisiones. N2 1263 conserva valor numérico 46296 verificado sin formato (presentación «octubre 2026»).
- 131 lecturas puntuales trazadas, con jurisdicción, instrumento y reservas; 24 diferenciales municipales GBA, 4 D’Alessio, 84 Zentrix, 13 Doxa Santa Fe y 6 Siri Gran Mendoza. UNDAV solo ficha N1. La ficha D’Alessio declara siete indicadores, cuatro nuevos y tres secundarios anteriores (2722–2724) no conciliados; no se incorporan estos últimos. Sin nuevas series ni pares; solo continúa la serie existente de imagen Milei de Zentrix (3033–3034), mismo universo/categorías y comparación octubre acreditada por Claude. Gestión Zentrix se mantiene puntual por ID de aprobación divergente. D’Alessio se conserva puntual hasta control de elegibilidad; no se extiende automáticamente su gestión histórica.
- Se conservan preguntas múltiples, balotajes sobre total, potencial sin sumas, deuda sin tamaño de base condicionada; no se completa Bregman/INDEC ni se ingresa voto Zentrix 33,2/29,3. Pendientes Ivanna: Siri octubre N1 312 vs N2; resolución del ID de aprobación y los tres secundarios D’Alessio.
- UX: Resultado fiscal después de ICC/ICG y antes de Presidencia histórica; cuatro cuadros más compactos con nota debajo; navegación interna consistente; notas SL al pie. Header sin «Corte general» y siglas ya validados, preservados.
- ICG noviembre ya presente: Radar 2,04, snapshot histórico 2,035244; la prueba local de parser y continuidad forma parte del build. Consulta directa 27/12: endpoint respondió con 301 registros, último 2026-11-01 = 2,035244 y variación 0,041308; parser validó además 9 mandatos y el endpoint respondió Access-Control-Allow-Origin: *. No se sustituye el corte.
- Candidato técnico exclusivamente; no se escribe en Drive ni se fusiona/publica sin autorización expresa posterior de Ivanna.

## 27/12/2026 — UX posterior a publicación PR #135 (candidato siguiente, sin despliegue)
- PR #135 fusionado en main (2a309a3) y producción Netlify verificada el 27/12. Base local cotejada byte a byte de archivos afectados con main.
- Nueva instrucción Ivanna: economía percibida inmediatamente después de Confianza UTDT; IPE a continuación; cuatro cortes de diciembre de Explanans/Pulso en mosaico compacto 2×2 siguiendo la presentación de Conversación digital (una columna en pantallas estrechas); Resultado fiscal y Presidencia ICG histórico al final, en ese orden. Se preservan las fuentes y las APIs. Navegación ajustada. En Imagen y gestión, lote puntual al final, después de antecedentes, y acceso a otros dirigentes.
- Cotejo con lectura N2 del cierre 27/12, sin repetir auditoría documental: se recuperan diez observaciones ya existentes de Pulso Research, 2543–2546 y 2553–2558 (CFK, Kicillof, Bullrich, Massa, Macri, positiva y negativa). Diciembre nominal, universo nacional; comparabilidad MEDIA, pregunta literal previa no verificada. Solo corte puntual agrupado por dirigente; sin nueva serie, sin variación, sin mezcla territorial ni nueva escritura N1/N2. Zuban PBA y diferenciales municipales CB permanecen separados.
- Candidato local; build y render aislado de los mosaicos aprobados. No push, PR, preview ni producción en esta intervención. Acumular con siguientes estudios para un único despliegue; validar visualmente en la próxima Deploy Preview.

### 27/12/2026 — RSS en el mismo candidato UX
- Diagnóstico de función Netlify en producción 17:29 ART: Clarín 2/2 OK; Ámbito 0/3 HTTP 403; Infobae 2/2, La Nación 3/3 y elDiarioAR 1/1 técnicamente OK, no habilitados para redistribución. Infobae remite autorización a contacto@infobae.com; La Nación y elDiarioAR sin permiso específico de exhibición RSS acreditado. Conservados como diagnóstico sin titulares.
- Se agregan política/economía de Letra P y Los Andes: sus páginas RSS oficiales ofrecen integración en sitios web (https://www.letrap.com.ar/contenidos/rss.html y https://www.losandes.com.ar/contenidos/rss.html, consultadas 27/12). Solo título, medio, fecha y enlace original. Sin scraping ni cuerpo de artículo. Consulta directa local de sus cuatro XML devolvió 403; pendiente comprobación desde Netlify, sin intentar eludir restricciones.
- Se amplía allowlist del cliente, pruebas de integración y manejo de canales parciales; se mantienen 72 h, límites, deduplicación, filtros, caché y comprobación de vigencia. No se modifica Monitor LEG.
