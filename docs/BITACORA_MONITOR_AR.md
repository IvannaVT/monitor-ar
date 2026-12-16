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
