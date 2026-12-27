# Monitor AR — hoja de ruta de imagen y gestión

**Corte documental:** 17/12/2026. **Estado:** V7 autorizado con adenda permanente de acreditación por fuentes periodísticas del 17/12; sincronización documental en PR separado. PR #108 incorporó la consolidación inicial; PR #109 incorporó una actualización parcial a main. El candidato P2 estricto permanece aislado y no es el código público. No se ha completado la implementación integral de las reglas V7. El estado de producción no se certifica en esta revisión.

Consultar [reglas metodológicas](REGLAS_METODOLOGICAS.md), [circuito de datos](MONITOR_AR_DATOS.md) y [bitácora](BITACORA_MONITOR_AR.md). No repetir la auditoría documental general.

## Punto de partida

- N1 y N2 actualizados y controlados según el informe de cierre de Claude; 19 pares favorables y 17 desfavorables recuperados, no equivalentes a pares publicables. No se reclasificaron todos individualmente.
- Diagnóstico del código y auditoría documental del repositorio: commit de referencia `ca3016481131b6e2d5daecd0e0aab6dcdbdf7125`, verificado como main en P0. Confirmar nuevamente antes de intervenir.
- Las reglas V7 no están aún implementadas integralmente en el generador público. Cierres documentales previos se reutilizan; las cinco incidencias selectivas fueron verificadas por Claude según indicación de Ivanna, no reauditar.

## Secuencia de trabajo (actualizada al 16/12)

| Etapa | Acción | Estado al corte |
| --- | --- | --- |
| P0 | Inventario documental y lectura del código vigente | Cerrada |
| P1 | Consolidación inicial y sincronización V7 de reglas, circuito, hoja de ruta y bitácora | Inicial integrada; V7 en PR documental, revisión pendiente |
| P2.1 | Confirmar versión vigente y diseñar esquema de metadatos y validaciones | Diseño documentado en rama P2 aislada |
| P2.2 | Captura, extractos y precontrol; mes nominal, identidad de ola, universo, evidencia, duplicados y reservas | Captura y precontrol en candidato aislado; actualizar desde cierres vigentes |
| P2.3 | Implementar contrato estricto, elegibilidad y controles transversales | Motor candidato aislado probado antes de V7; adaptación V7 y generadores públicos pendientes |
| P2.4 | Sincronizar mapping, cierres documentales, ejes de diciembre y dependencias | Parcial; PR #109 integrado; no promover candidato P2 completo ni resolver reservas automáticamente |
| P3.1 | Pruebas de fecha, olas, universos, duplicados, reservas, colisiones mensuales y consistencia transversal; comparar cobertura y documentar retiros | Pendiente |
| P3.2 | Regenerar una vez el JSON candidato tras controles; comprobar reproducibilidad y ausencia de cambios ajenos | Pendiente |
| P3.3 | Deploy Preview, revisión visual y funcional en escritorio/móvil, revisión humana | Pendiente |
| P4 | Publicar solo con autorización explícita, verificar despliegue y registrar resultado | Pendiente |

## Alcance y criterios de aceptación

Solo imagen presidencial, gestión y pares. No modificar bases maestras, diseño visual, economía, intención de voto, escucha social, inflación, Monitor LEG ni otros módulos; si una dependencia compartida requiere cambio fuera del alcance, elevarlo antes. Verificar que los paneles y tablas afectados se refieran a las mismas olas y fechas, y que los no afectados conserven sus datos.

La futura implementación deberá impedir imputaciones sin mes nominal acreditado, emparejamientos sin universo o identidad suficiente y duplicados confirmados; conservar datos excluidos en auditoría. Debe admitir tanto fuente primaria como secundaria periodística acreditada (máximo MEDIA), sin exigir PDF como condición única de elegibilidad. Verificar explícitamente la identificación del mes nominal por el medio (no fecha de campo/difusión), procedencia, suficiencia de evidencia, contradicciones, continuidad y pares. Los controles técnicos deberán distinguir falta de original de falta de evidencia. No habilitar ningún registro en bloque por esta adenda; documentar resultado del control individual. No resolver colisiones ni reservas por selección arbitraria. Comparar cobertura anterior y candidata y elevar las decisiones de publicación con reserva. Mantener los controles existentes, adaptando los que presuponen ejes hasta noviembre exclusivamente en el ámbito autorizado.

## Reanudación y mantenimiento

Retomar desde el primer paso pendiente, consultando la versión vigente y las reglas. No iniciar otra auditoría general. Registrar al cierre fecha, alcance, commit/PR, pruebas, decisiones y pendientes. No publicar sin autorización. Los detalles de acceso a fuentes internas permanecen en el entorno de trabajo autorizado.

## Estado contrastado del repositorio y prioridades V7

- Main de referencia de esta sincronización: `60a0d78f880be5c28c95b861efd71b4a70bc4700`, merge del PR #109. El PR figura cerrado y fusionado; no se verifica Netlify ni producción. La rama `feat/opinion-diciembre-p2` diverge de main (26 commits adelante, 2 detrás al cotejo); no se incorpora a esta rama documental.
- Candidato P2: diseño/captura, motor estricto, revisión integral aditiva y lotes A1/A2 documentados en la rama experimental. A2 reportó CI 49818866372 y 49818866398 exitosas, 323 observaciones, 159 sin reserva, 55 con reserva, 45 pares; cifras de un corte anterior, no elegibilidad V7 ni conteo vigente de producción. Preclasificaciones de 55 reservas y 136 diferencias históricas son antecedentes de trabajo; no utilizarlas como certificación sin control del artefacto y trazabilidad. La equivalencia conceptual de gestión y el umbral de tres requieren recalcular elegibilidad e impactos, incluyendo las celdas sin reserva. Decisión 2 sobre discrepancias no autorizada en bloque; la excepción Pulso 2541/2542 no exime continuidad.
- PR #109: los controles del PR reportaron éxito; JSON de 67 a 73 pares y 34 a 39 cambios. No implica certificación metodológica. El 56,1 de Zentrix junio y los valores AtlasIntel septiembre se conservan; nota CELAG 60,7 visible. Ver revisión técnica #109, revisión 6375002201, y bitácora.

| Prioridad | Pendiente técnico/documental | Responsable habitual |
| --- | --- | --- |
| 1 | Filtro único y pruebas de exclusión de duplicados en todos los generadores; Pulso 2377 → principal 1950. | GPT |
| 1 | Excluir datos con inconsistencia temporal no resuelta (142,143,1206,1337,1364,1573,2152,2154); controlar mes nominal y colisiones sin promediar. | GPT |
| 1 | Implementar umbral de tres olas consecutivas equivalentes, separar elegibilidad de reservas y admisión; unificar gestión positiva/negativa sin alterar instrumentos. | GPT |
| 1 | Adecuar contrato de evidencia, filtros y pruebas para fuentes periodísticas (adenda 17/12): admitir sin PDF si cumplen requisitos, MEDIA como máximo, mes nominal explícito, procedencia trazable, sin contradicciones y controles de serie/pares. Evaluar impacto y candidatos sin alta duplicada; no cambiar generadores ni producción por esta sincronización documental. | GPT; Claude para conciliación de registros autorizada |
| 1 | Sincronizar altas de diciembre ya registradas (Mide, Pulso, QSocial retrospectivo separado), sin dar altas repetidas; no sumar Pulso 2611 y componentes; validar elegibilidad antes de mostrar. Los tres IPC nacionales de noviembre, ya informados en N2, requieren integración en su propio módulo autorizado. | GPT |
| 2 | Zentrix: cuatro pares desfavorables y tres cambios requieren acreditar identidad y continuidad; evitar preferencia automática por menor fila en pares positivos. | GPT, consulta selectiva a Claude solo si falta evidencia |
| 2 | AtlasIntel septiembre: vincular 1203/1204 y 2455/2456 a ola acreditada (N1 304/382), distinguir ficha primaria de fuente retrospectiva, muestra y margen de error; no reauditar ni modificar porcentajes. | GPT |
| 2 | M&F junio 340/341: sincronizar denominación de cierre; CELAG: categorías/trazabilidad y rótulos de valoración negativa en superficies dinámicas, mantener 60,7. | GPT |
| 3 | Regenerar candidato a partir de maestros vigentes, comparar históricos, pruebas de consistencia y revisión visual; un PR y un Deploy Preview. | GPT |
| 4 | Resolver excepciones pendientes, aprobar fusión/producción y verificar publicación. | Ivanna → GPT |

La sincronización documental no autoriza ejecutar estos pendientes. No trasladar al sitio automáticamente el candidato experimental. Revisar la documentación y el estado de main de nuevo antes de intervenir. Adecuar tareas programadas por separado si Ivanna lo solicita; GPT secundarias y Claude originales de Drive, sin escritura automática. Los trabajos de otros módulos requieren su propio alcance autorizado.

### Lote incremental 17/12/2026 — candidato para revisión
Implementación circunscrita a las altas/acreditaciones de la transferencia Claude del 17/12 (N1 502, N2 2677), con controles verificables en `scripts/validar_lote_opinion.py`. Excepciones individuales UdeSA noviembre e Isasi septiembre autorizadas por Ivanna; sin extensión automática a pares. Giacobbe y restantes incidencias conservan reserva; el candidato P2 estricto global y los controles de históricos previos no quedan certificados por este lote. Revisar el PR y únicamente después de «Publicá» considerar fusión/producción.


### Secuencia autorizada de unificación de IDs
1. [x] Crear y verificar estado estructurado N2, actualizar el diccionario y aplicar filtro compartido al candidato técnico local, sin Deploy Preview.
2. [x] Renombres y tratamiento específico de los 15 IDs retenidos releídos el 18/12. Claude marcó 12 duplicados adicionales: 306–316 → 1015–1025, 2376 → 1948. N2 2624 ok, 45 confirmados, 7 posibles. Conservar AF:AH y no repetir.
   - [x] Claude: cierre de colisiones 18/12; ampliar clave con año/mes del dato; 2329–2334 posibles duplicados de 2487–2492. GPT releyó 2.676 registros: cero claves repetidas ok. No reauditar D’Alessio.
   - [x] GPT: preparar puerta técnica local de colisiones y alinear UDESAESPOP, ATLASINTEL y MANAGFIT; sin regenerar extractos/JSON ni disparar despliegue.
3. [x] GPT: registro estructurado y proyección completa N2 renovados y conciliados; 15 IDs releídos por delegación de Ivanna, extractos/mapping integrados y candidato generado. Conservar reservas documentadas. Comparar cobertura real antes de realizar búsquedas secundarias.
4. [ ] Ejecutar controles y abrir un único Deploy Preview del lote consolidado. Publicación independiente y expresamente autorizada.

### Eje 2027 — decisión Ivanna 19/12/2026
- [x] Composición, renovación por bloque y territorio; conexión API independiente y corte base local contrastado.
- [ ] Validar visualmente en el próximo Deploy Preview consolidado, verificar CORS desde Netlify, integrar cronograma y resultados oficiales cuando estén disponibles; evaluar histórico compartido de cambios sin despliegues automáticos.

### Candidato incremental 27/12/2026
- [x] Relectura de las filas del cierre Claude (N1 527/N2 3133) y control íntegro de identidades/estados.
- [x] Integración reproducible de lecturas puntuales y continuidad acreditada de imagen Zentrix; sin series nuevas ni pares nuevos.
- [x] Implementación de UX consolidada: orden de indicadores, compacidad, navegación y notas SL.
- [x] Consulta ICG en vivo: 301 registros y noviembre validado; parser de mandatos correcto.
- [ ] Confirmar preview final y publicación; solo tras aprobación expresa.

### UX siguiente al PR #135 · 27/12/2026
- [x] Reordenar economía y gráficos fiscales/histórico, compactar Explanans y Pulso; llevar las mediciones puntuales de Imagen al final.
- [x] Recuperar diez observaciones de otros dirigentes en diciembre (Pulso Research) como corte puntual, sin continuidad automática.
- [x] Pruebas locales de construcción, regeneración y render aislado.
- [ ] Acumular con siguiente lote, abrir una sola vista previa, comprobar layout real en navegador y publicar solo tras autorización.
