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
