# Monitor AR — reglas metodológicas

**Fecha de consolidación:** 14/12/2026. **Ámbito:** Monitor AR; implementación prioritaria en imagen presidencial, gestión nacional y sus pares (IMG, GESTION y PARES). Las reglas siguientes consolidan decisiones de la titular registradas en el proyecto; no sustituyen sin revisión las reglas específicas de otros módulos ni constituyen una certificación de los datos ya publicados. Consultar también [circuito de datos](MONITOR_AR_DATOS.md), [hoja de ruta](HOJA_DE_RUTA.md), [bitácora](BITACORA_MONITOR_AR.md) y antecedentes. Ante conflicto dentro del ámbito indicado, prevalece la decisión metodológica posterior expresamente autorizada; elevar los casos no definidos.

## 1. Fuentes y trazabilidad

- Nivel 1: catálogo de informes y fichas. Nivel 2: observaciones e indicadores. Los originales y las bases maestras se conservan en su ubicación autorizada. Los extractos versionados son insumos de generación, no nuevas bases maestras.
- Cada observación debe poder remitirse al informe, indicador, pregunta, categoría, unidad, universo, fuente, localización documental y registro de origen; conservar el dato original y documentar sus transformaciones, correcciones y reservas.
- Priorizar fuente original acreditada y registros mejor documentados. Identificar fuentes secundarias y sus límites (evidencia como máximo MEDIA según los antecedentes); no equipararlas automáticamente a fuente primaria. Conservar su trazabilidad y la nota metodológica general vigente. No sustituir un original por un agregador sin justificación.
- Verificar el año efectivo, la ola y la identidad del documento: nombre, carpeta, archivo comprimido o fecha de carga no acreditan por sí mismos identidad. Una copia documental solo equivale al original cuando está acreditada.

- Fuentes secundarias válidas (Ivanna, 16/12/2026): incluye https://encuestas-argentinas.com/encuestas/. Rige el mismo límite: identificadas como secundarias y con comparabilidad máxima MEDIA.

## 2. Temporalidad

- Decisión de Ivanna (15/12/2026, reafirmada el 16/12/2026): la referencia del producto es el **mes nominal de portada del informe**, con año acreditado. Sustituye el criterio anterior de publicación original.
- Registrar por separado el período de campo, el mes nominal, la fecha de publicación original, la difusión secundaria y la consulta. No deducir el mes nominal de nombres o rutas de archivo, su creación ni el campo. La falta de fecha de publicación no impide imputar el mes nominal.
- Un mes nominal no acreditado queda pendiente de imputación temporal; conservar el registro y su evidencia. No convertir un dato pendiente en publicable por el mero hecho de tener un porcentaje. Las fechas parciales no se completan inventando un día.
- Mantener coherencia temporal entre IMG, GESTION y PARES; extender los ejes según las ediciones admitidas y el corte autorizado. Si dos olas válidas comparten mes nominal, preservar ambas identidades y elevar la decisión de representación antes de elegir una celda mensual. No promediar.

## 3. Medición y comparabilidad

- Imagen personal y valoración de gestión son preguntas distintas; aprobación presidencial, evaluación del gobierno y otras medidas no son equivalentes por defecto. Mantener categorías y unidades de origen. No mezclar encuestas convencionales con escucha social ni presentar un proxy como medición directa.
- Un par exige misma consultora/serie acreditada, misma ola y mismo universo acreditado; dos universos vacíos no prueban equivalencia. Coincidir en mes, porcentajes o archivo no basta si la identidad de la ola sigue en duda. No extrapolar fechas, universo o muestra de una ola a otra.
- Evaluar por separado el par favorable (imagen positiva y aprobación) y desfavorable (imagen negativa y desaprobación). Cada par conserva ambas observaciones y su evidencia. La brecha se define como gestión menos imagen, en puntos porcentuales; no es un promedio ni una estimación individual.
- Cambios entre olas consecutivas solo si son comparables y ambas contienen el par; no saltar una ola intermedia incompleta para presentar el cambio como consecutivo.
- No inventar, promediar, interpolar ni completar por diferencia. Solo se admiten sumas expresamente autorizadas de categorías mutuamente excluyentes con igual denominador; registrar componentes y cálculo. No completar categorías omitidas.
- Preservar precisión de la fuente acreditada; documentar discrepancias o redondeos sin elegir arbitrariamente.

## 4. Identidades, duplicados y estados

- Normalizar variantes acreditadas de una misma consultora/serie (p. ej. QSocial/QMonitor cuando se acredite que es la misma serie), no fusionar series o preguntas distintas.
- Excluir duplicados confirmados de la representación pública sin borrar registros. Identificar posibles duplicados sin resolución automática. No seleccionar por menor número de fila ni por mera coincidencia numérica.
- Distinguir **recuperado** (hay evidencia del valor), **comparable** (identidad, pregunta y universo acreditados) y **publicable** (además, cumple los requisitos del producto, temporalidad y revisión correspondiente). Conservar reservas explícitas; no declarar comparable sin reserva un dato con discrepancias pendientes.
- Una eventual publicación con reserva requiere justificación específica y revisión de la titular. No convertir las reservas en permisos automáticos. Una reserva que impide acreditar mes nominal o identidad de ola no se resuelve con una nota.
- Los históricos no se arrastran automáticamente si incumplen reglas vigentes. Documentar los cambios de cobertura, reubicaciones y exclusiones antes de publicar; preservar el antecedente.

## 5. Intervención y publicación

Consultar reglas, hoja de ruta y bitácora al iniciar. Trabajar de manera incremental, sin repetir auditorías cerradas. No modificar bases maestras, código ni producción sin autorización explícita. Usar rama independiente, revisión de diff, pruebas de consistencia, Deploy Preview y revisión humana. Registrar al finalizar el alcance, fuentes, cambios, pruebas, commit o PR y pendientes. No mezclar la intervención de imagen–gestión con otros módulos sin autorización. La generación determinista y los chequeos técnicos no prueban por sí solos veracidad documental.
