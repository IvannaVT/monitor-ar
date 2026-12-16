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

## 15/12/2026 — Transferencia Claude → ChatGPT y precontrol P2

- P1 fusionada mediante PR #108 (main de referencia b08787925db473973ce58d771b281eba04699281). Se aplica el circuito de colaboración del 14/12: Claude mantiene N1/N2 con autorización; ChatGPT metodología, extractos, integración y pruebas. Auditorías trimestrales y controles selectivos. GitHub primero; Netlify solo para validación final y publicación autorizada.
- Transferencia informada: Equipo Mide diciembre (10 filas), Pulso Research diciembre (62), ICC noviembre (6), QSocial Balance del año (3) y RIAL septiembre (solo N1). Relectura selectiva N2 2534–2614: 81 filas, recuentos coincidentes y sin duplicados de clave informe/indicador/categoría dentro del lote. RIAL no es encuesta. Las fechas de Mide, Pulso e ICC tienen precisión mensual aportada por la titular; no inventar día. QSocial pendiente, universo/campo no informados, comparabilidad baja; no imputar a diciembre ni fusionar con QMonitor. Las tres cifras retrospectivas de QSocial tienen comparación enero–noviembre, no mensual/trimestral.
- Incidencia de identidad N1 durante el control: primera lectura ubicaba Mide 489, Pulso 490, RIAL 491, ICC 492; lectura posterior ubicó D'Alessio 489, Mide 490, Pulso 491, RIAL 492, QSocial 493. La búsqueda acotada por identificador exacto del original ICC no devolvió ficha N1, pese a que N2 conserva sus seis filas y una lectura anterior había acreditado noviembre. Posible desplazamiento o cambio concurrente; no asumir causa. Se requiere cierre de conciliación de N1 por identidad documental antes de regenerar el lote completo. No modificar maestros ni crear una ficha duplicada. El ICC ya figura en el Radar (40,99); reemplazar su trazabilidad solo tras conciliar.
- Confirmados en lectura N2: duplicados 1230→1152, 1234→1114 y 2377→1950; no eliminar maestros. El último todavía alimentaba una fila de evolución. Los extractos candidatos excluyen estas tres filas donde existían y reemplazan la referencia 2377 por 1950. Se normalizan los IDs nacionales de imagen de Milei ya acreditados, sin alterar valores ni IDs de estudios territoriales. Preservar 1240 (Zentrix). Los números de fila se refieren a la lectura de esta corrida, no son identificadores permanentes.
- Reservas: Mide sin universo explícito; no admitir pares solo porque los textos vacíos coincidan. Referencia anterior de voto LLA es secundaria; no confundir con observación nueva. Pulso usa categorías de voto sin proyección: suma 36,2 expresamente autorizada, no sumar con componentes ni comparar mecánicamente con una categoría previa no equivalente; mantener las diferencias de pregunta. QSocial: propuestas de ID a validar; no modificar N2.
- Estado: corrección técnica acotada de extractos/mapping y regla de IDs, en rama feat/opinion-diciembre-p2. Pruebas de candidato sin deploy. Pendiente P2 completo: snapshot estable, metadatos de publicación/ola/universo y reservas, reconciliar serie histórica y nuevos datos, generar JSON final, revisar diff y validar un solo Deploy Preview. No equiparar este control con cierre de P2.

### Resultado del precontrol

Commit técnico 6095a80f3233b311901e84e15f1d82bb3d275188; [ejecución 49642022486](https://github.com/IvannaVT/monitor-ar/actions/runs/49642022486) completada con éxito: tres pruebas específicas y nueve pruebas del build vigente. La regeneración acotada modifica EVOL, PARES y PREGUNTAS_ESPECIFICAS; conserva IMG, GESTION, CONS, ICC, ICG, IPC, IPC_FULL, IPCBA_FULL y los ejes comprobados. Ningún duplicado confirmado aparece en trazabilidad N2. Artefacto temporal opinion-precontrol-no-publicable (ID 16925699595, vence 2027-01-14T20:39:28Z). Las altas del nuevo lote no se integraron; se mantiene el bloqueo de conciliación N1. Sin PR ni publicación.

### Aclaración posterior de la titular — 15/12/2026

Ivanna informó que retiró el informe ICC de la ubicación incorrecta. Esto explica la ausencia de la ficha observada; se cancela la solicitud de búsqueda adicional a Claude por ese motivo. No se interpreta la retirada como invalidación de las cifras. El ICC ya publicado se conserva sin cambios; las seis observaciones N2 del lote permanecen en reserva para sustituir su trazabilidad hasta acreditar la ubicación y vinculación documental correctas. No recrear la ficha ni modificar N1/N2 sin autorización. La incidencia ICC no bloquea la implementación técnica P2 ni el tratamiento de los demás estudios conforme a sus reservas. No constituye cierre de conciliación documental del ICC ni autorización de publicación.

### Ratificación de QSocial y actualización económica — 15/12/2026

La titular acreditó visualmente la publicación de QSocial «Balance del año» en diciembre de 2026. Sustituye las menciones anteriores de publicación pendiente. No inventar día ni asignar a noviembre la fecha de publicación de las cifras retrospectivas. Se mantienen universo y campo no informados, comparabilidad BAJA y separación de QMonitor. No se realizaron escrituras en N1/N2; la acreditación se registra para la preparación de extractos. El IPC INDEC de noviembre fue acreditado directamente en el informe oficial del 15/12 (1,5% mensual; 28,3% acumulado; 31,9% interanual). Candidato separado feat/ipc-noviembre-2026, commit de implementación 932e5bf31e498e7da971d59108f132aa70e609ff, CI 49657455749 exitosa; conservar las series de opinión y consolidar sin despliegue intermedio. El resto de P2 continúa pendiente.

### P2.2–P2.3 — captura de opinión y contrato ejecutable

Captura selectiva de N1/N2 al 15/12/2026: se leyó el maestro para regenerar (no se reextrajeron PDF). Se verificó el lote de 81 filas y se seleccionaron 322 observaciones de imagen presidencial/gestión nacional y las tres retrospectivas QSocial. Unión por identidad de documento, consultora, año y fechas de campo, con las acreditaciones expresas de Ivanna y la excepción documentada D'Alessio web del 17/11. La fecha parcial conserva mes/año, las fuentes retrospectivas sin ola acreditada no heredan publicación. Se preservan observaciones con reserva, duplicados confirmados y colisiones en auditoría. No se añaden enlaces a documentos internos. El resto de los indicadores del lote se preserva para integración en sus módulos correspondientes.

Se agregó el modo aislado `scripts/build_radar_data.py --p2-candidato` y el módulo `scripts/opinion_p2.py`. Produce series estrictas y candidatos con reserva separados, pares por identidad de ola y universo acreditado, colisiones sin selección arbitraria, retrospectivas QSocial independientes e informe de impacto respecto del histórico publicado. Se inhiben cambios entre olas hasta acreditar continuidad y equivalencia; no se utiliza el generador heredado para afirmar comparabilidad. No se cambian aún las series consumidas por el sitio; no promover históricos faltantes o reubicados sin revisión de impacto y compatibilidad de los paneles. CI aislada, sin PR ni Netlify. El estado de pruebas se registrará al comprobar la ejecución.

### Resultado de P2 — candidato metodológico aislado

Commit inicial 26904f1a99a770b0aa5fe230eaca71da9ce6966e; primera corrida falló por una fixture de prueba que no aceptaba rol nulo de QSocial (no por inconsistencia de los datos). Corregido en cf4a9ae8a27928d103f471336090010893892858. Reutilizadas las acreditaciones del cierre documental del 14/12: D'Alessio mayo/agosto, septiembre/octubre y AtlasIntel octubre/noviembre. Distinción explícita valoración/aprobación; equivalencias de pares limitadas a casos documentados. QSocial conserva publicación diciembre y comparación retrospectiva enero–noviembre. AtlasIntel nominal noviembre conserva reserva de campo; Mide universo no acreditado; Pulso imagen con redacción literal no visible, gestión sin esa reserva.

[CI P2 49674931812](https://github.com/IvannaVT/monitor-ar/actions/runs/49674931812): exitosa; 11 pruebas específicas, generación byte a byte reproducible de tres archivos, 9 pruebas de regresión y build anterior intacto. Precontrol 49674931790 también exitoso (3 pruebas específicas y 9 vigentes); se limitó el disparador de precontrol para evitar repetirlo por cambios independientes. Artefacto opinion-p2-candidato-no-publicable ID 16943157307, vence 15/03/2027 23:33 UTC. Resultado: 322 observaciones; 42 celdas candidatas sin reserva, 12 con reserva, 3 retrospectivas, 245 no admitidas por publicación, 14 por identidad, 5 duplicados excluidos, 1 valor no validable; 64 pares evaluados, 14 candidatos sin reserva y ninguna colisión entre las celdas admitidas. 226 diferencias respecto de la representación histórica (114 IMG y 112 GESTION), incluyen nombres/composición y fechas, no equivalen a 226 errores ni autorizan retiros. Sin cambios longitudinales calculados hasta acreditar continuidad.

El candidato contiene eje hasta diciembre; en diciembre están los ocho valores Mide/Pulso, separados por reserva (2 de gestión de Pulso sin reserva; 6 restantes con reserva), y 4 de AtlasIntel nominal noviembre con reserva; tres cifras QSocial se mantienen fuera de las series ordinarias por su naturaleza retrospectiva. No se promovió ningún JSON a producción, ni se alteró el histórico publicado. Próximo paso P2.4: revisar por identidad las diferencias, reutilizar las acreditaciones ya documentadas, corregir mapping y dependencias de paneles; revisar reservas y cobertura antes de construir el único candidato integral. No repetir auditoría general ni reabrir la extracción documental. Sin PR, main ni Netlify.

### P2.4 — decisión nominal y transferencia incremental (15/12/2026, 21:10 ART)

Ivanna autorizó el lote técnico tras la revisión del mapping. La regla de referencia pasa a mes nominal de portada; fecha original de publicación ya no bloquea, campo no determina la fecha pública. La captura previa se conserva como antecedente. Relecturas acotadas N1 456/493 y N2 2615, 998–1013, 631; se verifica el alta Proyección mayo 34,0 y las marcas de Isasi, con seis filas únicas intactas. Se incorpora overlay de candidato con 2615, exclusiones confirmadas 14/15-12, identidades documentales selectivas (Isasi jun–ago, Synopsis ago, Proyección jun/ago), alias por consultora y referencias primarias Proyección 2524/2525 en lugar de 483/2478. No se cambian IDs maestros, valores ni históricos. QSocial separado, IDs canónicos solo de lectura y retrospectiva fuera del eje ordinario; ambiguos 1940–1942, 2383–2384 y QMONITOR_QSOCIAL_2026_08_NAC sin reclasificar. Vozna 631 es PBA, no una observación nacional. Reservas abiertas: Isasi agosto 42/48 p.3, Zubán 36,0/36,1, Proyección junio 51,5/51,6, universo Synopsis distinto, Trends e ICC. Se actualiza motor aislado, ejes y pruebas; las dependencias EVOL/CROSS se mantienen pendientes de integración sin modificar salida histórica. No main, PR, Netlify ni N1/N2. CI debe verificarse antes de acreditar resultados.
