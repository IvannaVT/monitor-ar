# Monitor AR — hoja de ruta de imagen y gestión

**Corte:** 14/12/2026. **Estado:** auditoría documental y control de escritura cerrados según los informes de Claude; diagnóstico técnico de solo lectura realizado por ChatGPT. Consolidación documental propuesta en rama independiente; pendiente revisión y fusión autorizada. No se ha implementado la corrección del generador.

Consultar [reglas metodológicas](REGLAS_METODOLOGICAS.md), [circuito de datos](MONITOR_AR_DATOS.md) y [bitácora](BITACORA_MONITOR_AR.md). No repetir la auditoría documental general.

## Punto de partida

- N1 y N2 actualizados y controlados según el informe de cierre de Claude; 19 pares favorables y 17 desfavorables recuperados, no equivalentes a pares publicables. No se reclasificaron todos individualmente.
- Diagnóstico del código y auditoría documental del repositorio: commit de referencia `ca3016481131b6e2d5daecd0e0aab6dcdbdf7125`, verificado como main en P0. Confirmar nuevamente antes de intervenir.
- Las reglas nuevas no están aún implementadas en el generador. Los pendientes documentales se preservan sin bloquear el diseño técnico.

## Secuencia de trabajo

| Etapa | Acción | Estado al corte |
| --- | --- | --- |
| P0 | Inventario documental y lectura del código vigente | Cerrada |
| P1 | Consolidar reglas, hoja de ruta y bitácora; actualizar README y procedimiento | Rama documental, revisión pendiente |
| P2.1 | Confirmar versión vigente y diseñar esquema de metadatos y validaciones | Pendiente |
| P2.2 | Abrir rama de implementación autorizada; preparar extractos N1/N2 con publicación, identidad de ola, universo, evidencia, duplicados y estado de validación; preservar maestros | Pendiente |
| P2.3 | Corregir `scripts/pares_imagen_gestion.py` y `scripts/build_radar_data.py` | Pendiente |
| P2.4 | Revisar `data/radar_mapping.json` (212 asignaciones IMG/GESTION al commit de referencia); adaptar ejes a diciembre de 2026 y revisar dependencias | Pendiente |
| P3.1 | Pruebas de fecha, olas, universos, duplicados, reservas, colisiones mensuales y consistencia transversal; comparar cobertura y documentar retiros | Pendiente |
| P3.2 | Regenerar una vez el JSON candidato tras controles; comprobar reproducibilidad y ausencia de cambios ajenos | Pendiente |
| P3.3 | Deploy Preview, revisión visual y funcional en escritorio/móvil, revisión humana | Pendiente |
| P4 | Publicar solo con autorización explícita, verificar despliegue y registrar resultado | Pendiente |

## Alcance y criterios de aceptación

Solo imagen presidencial, gestión y pares. No modificar bases maestras, diseño visual, economía, intención de voto, escucha social, inflación, Monitor LEG ni otros módulos; si una dependencia compartida requiere cambio fuera del alcance, elevarlo antes. Verificar que los paneles y tablas afectados se refieran a las mismas olas y fechas, y que los no afectados conserven sus datos.

La implementación deberá impedir imputaciones sin mes nominal acreditado, emparejamientos sin universo o identidad suficiente y duplicados confirmados; conservar datos excluidos en auditoría. No resolver colisiones ni reservas por selección arbitraria. Comparar cobertura anterior y candidata y elevar las decisiones de publicación con reserva. Mantener los controles existentes, adaptando los que presuponen ejes hasta noviembre exclusivamente en el ámbito autorizado.

## Reanudación y mantenimiento

Retomar desde el primer paso pendiente, consultando la versión vigente y las reglas. No iniciar otra auditoría general. Registrar al cierre fecha, alcance, commit/PR, pruebas, decisiones y pendientes. No publicar sin autorización. Los detalles de acceso a fuentes internas permanecen en el entorno de trabajo autorizado.

## Actualización de estado — 15/12/2026

P1 cerrada (PR #108). P2.1 diseño y contrato documentados; P2.2 captura de N1/N2 y precontrol de duplicados completados para este alcance; P2.3 motor P2 estricto implementado como candidato aislado, pruebas exitosas. P2.4 pendiente: revisión de las 226 diferencias de representación histórica, resolución de reservas e identidades pendientes mediante evidencia ya disponible, mapping y adaptación de las dependencias de IMG/GESTION/PARES. No sustituir las series del sitio por el candidato estricto todavía. P3 y P4 siguen pendientes. Ver [candidato P2](P2_CANDIDATO_20261215.md) y bitácora; no confundir el artefacto candidato con publicación ni iniciar nuevos despliegues.

## Actualización P2.4 — transferencia 15/12/2026, 21:10 ART

Decisión posterior de Ivanna: mes nominal de portada, no fecha original de publicación. Se conserva la captura previa y se aplica una capa incremental aislada en `data/radar_mapping.json` (opinion_p2_nominal), con N2 2615, duplicados confirmados, identidades acreditadas, reservas y alias sin alterar maestros. Ejes MI/MG candidatos hasta diciembre. No se altera el mapping heredado consumido por el sitio ni se promueve el candidato. EVOL y CROSS siguen pendientes de integración y prueba visual; conservar históricos y resolver diferencias/identidades y reservas antes de P3. No fusionar ni desplegar sin autorización.

## Integración técnica de revisión — 15/12/2026

Se adapta el contrato de los cinco paneles en una capa aditiva `OPINION_P2_REVISION` del JSON integral. No se modifica el histórico ni el HTML publicado. La revisión HTML autónoma permite ver cifras candidatas, auditoría, reservas y antecedentes separados. Se cotejaron identidades de 36 filas con N1/N2 (sin reabrir PDF); reservas y duplicados no autorizados se conservan. P2.4 técnica en revisión; P3 no cerrada: falta validación documental, revisión humana y adaptación definitiva al sitio tras decisiones de impacto. Sin despliegue.

## Cierre documental transferido — 15/12/2026 21:23 ART

Se incorpora al candidato la verificación de Claude: Isasi agosto 42/48, aprobación explícita, reserva de ratificación cerrada; Zubán septiembre 36,0 y Proyección junio 51,6 se mantienen con reserva. N2 2208 vinculado solo en candidato a N1 57 por evidencia visual p.13; AE y J del maestro siguen pendientes de autorización. Sin escrituras maestras ni promoción a producción.

## Control de escrituras documentales — transferencia 21:34 ART

Claude ejecutó cinco escrituras autorizadas de metadatos N2 (AD516, AD482, AD2208, J2208, AE2208); GPT las releyó y acreditó en el candidato. No cambia ningún porcentaje. Se mantienen las dos discrepancias de 0,1 pp; no se aprueba su publicación sin reserva. Se conserva el resultado anterior de CI 49684794668 (17 pruebas específicas y 9 regresiones) y se verifica nuevamente el candidato. Las identidades pendientes de Zentrix/QMonitor requieren acreditación por ola; se localizaron fichas y antecedentes sin promover series retrospectivas. Sin modificación de maestros por GPT ni despliegue.

## P2.4 — vinculaciones retrospectivas selectivas

Acreditación parcial de Zentrix y QMonitor con evidencia ya registrada por edición: 11 observaciones vinculadas a N1 propio, 2 con reserva de valor/contraste, sin imputar fechas de campo. Se mantienen cinco posibles duplicados Zentrix y las olas sin evidencia directa suficiente. N1 293 presenta recuento histórico de 125 y alerta de 11 filas existentes de otros módulos; fuera de alcance de escritura. La revisión sigue abierta; no promover candidato ni sustituir histórico.

## P2.4 — revisión visual de la titular

Registrar las diez incidencias cotejadas, sin repetir auditoría. Se cierran reservas de ratificación de N2 1804 y 1604; AtlasIntel 2453/2454 recuperan pregunta literal pero mantienen reserva de campo. Pulso noviembre mantiene total publicado 59,6 y reserva de comparabilidad. OPSA imagen total confirmado por Ivanna, edad y antecedente de denominador pendientes; Synopsis temporalidad no inequívoca. Equipo Mide y Pulso diciembre: cifras confirmadas, universo/pregunta respectivamente no acreditados. Analogías ficha y fuente correctas verificadas; no inferir elegibilidad ni denominadores. QMonitor octubre valor ratificado, condición de votar no explicitada. Candidato aislado, sin cambios maestros/producción.

## P2.4 — segunda ronda de cotejo visual

Synopsis agosto: mes confirmado; N2 470 posible duplicado de 965, conservar sin nueva celda. OPSA nacional septiembre: identidad de tres observaciones acreditada con N1 214, con reserva por universo declarado 18+ frente a estrato 16–20 y denominador de imagen. AtlasIntel: 4063 casos, publicación 02/12, noviembre nominal; discrepancia de fechas de campo 23–27 transferidas vs 25–29 web oficial, no completar. QMonitor octubre no se acredita con ficha de QSocial 2025. Equipo Mide nacional confirmado, edad no declarada. Candidato sin escrituras maestras ni despliegue; A1 continúa pendiente.

## P2.4 — precisión de antecedentes OPSA y AtlasIntel

Corrección de lectura del estrato OPSA 16–20: 8%, no 6%; distribución suma 99% por redondeo declarado. Mantener reserva etaria; no unir Monitor Socio Político nacional con AMBA ni Inseguridad Nº14. AtlasIntel octubre nominal corresponde a campo 5–9/11, 2364 casos y publicación 13/11, verificado en ficha oficial; noviembre nominal 4063 casos, reserva por PDF 23–27/11 (transcripción de Ivanna, PDF no accesible a GPT) vs web oficial 25–29/11. No reasignar meses ni modificar porcentajes. A1 pendiente.

## P2.4 — integración lote A1

22 vínculos N1/N2 de 9 ediciones acreditados en overlay; 20 sin reserva adicional y 2 con reserva de producto (M&F junio, N1 49/N2 340–341). Se preservan porcentajes, series y fuente; Pulso octubre 1557 recibe identidad existente N1 333 y se cierra reserva de campo por ficha propia, sin imputar fechas. No se infiere continuidad. A1 aplicado; A2 requiere clasificación selectiva de reservas; no promover a producción.

## P2.4 — lote A2 (16/12/2026)

Sobre los 12 registros del lote original, 3 OPSA ya vinculados, 8 nuevos vínculos con reserva (Giacobbe mayo/julio/agosto y Rubikon julio) y 1 posible duplicado Synopsis 470→965 pendiente de decisión. No generar segunda celda. Se mantienen universo y denominador bajo reserva, sin nuevas extracciones ni modificaciones maestras. Próximo paso: clasificar reservas según impacto individual/pares y preparar decisiones de publicación; conservar histórico. Sin despliegue.

## P2.4 — decisiones de la titular 16/12/2026

Reafirmado el requisito de tres mediciones consecutivas metodológicamente equivalentes para elegibilidad de series públicas. Decisión 3 afirmativa: N2 Pulso diciembre 2541/2542 (36,4/61) admisibles con nota de pregunta literal no disponible, sujeta al umbral longitudinal y demás controles. Decisión 4: aprobación y valoración equivalentes en Gestión Nacional, representación común, no selector de dos medidas; preservar instrumento de origen y no inferir continuidad por equivalencia conceptual. Recalcular elegibilidad sobre las 159 celdas sin reserva y observaciones con reserva autorizada; auditar posibles colisiones al unificar gestión, reevaluar 26 diferencias de representación y pares según nueva regla sin presuponer comparabilidad. No autorizar las otras 13 observaciones reservadas en bloque: decisión 1 subordinada a tres mediciones, decisión 2 no autorizada. Implementación técnica aún pendiente; candidato A2 y producción intactos. Claude continúa las cinco incidencias selectivas.
