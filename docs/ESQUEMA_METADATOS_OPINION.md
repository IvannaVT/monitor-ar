# P2 — contrato de admisión de observaciones (15/12/2026)

Propuesta de implementación incremental; no es certificación de datos publicados. La unidad de origen es documento + ola + indicador + categoría + universo. Número de fila = localizador de una versión, no clave permanente. N1 aporta identidad documental y fecha de publicación acreditada; N2 aporta observación, período de campo, pregunta, universo, unidad, categoría, valor, comparabilidad y notas. Conservar IDs originales y equivalencias, sin escribir maestros desde este circuito.

| Campo | Regla |
|---|---|
| id_informe / id_documento | identidad de informe acreditada; no deducir equivalencia por mes, consultora o valor |
| id_ola / id_serie | identidad explícita; QSocial ≠ QMonitor; varias olas de una misma publicación no se fusionan |
| publicacion_original / precision / evidencia | YYYY-MM o YYYY-MM-DD acreditado; conservar literal, sin completar día; desconocido = pendiente |
| campo_inicio/fin / mes_nominal | separados de publicación |
| universo_original / universo_id | vacío o no informado = no acredita equivalencia; no inferir de otra edición |
| indicador_original / canonico / categoria / unidad | conservar significado, no fusionar preguntas ni cortes territoriales |
| estado_fila / duplicado_de / observaciones | excluir duplicados confirmados; posible duplicado = reserva, no decidir por menor fila |
| evidencia / comparabilidad / reserva / estado_publicacion | recuperado, comparable y publicable distintos; aprobación humana de reservas |
| fuente / localizador / revision | preservar origen y versión de extracción; enlaces privados no se añaden a documentación pública |

Controles: identidad N1/N2 por documento antes de generar; fecha acreditada para imputar mes; una ola por celda salvo decisión explícita, sin promediar. Pares favorable/desfavorable independientes con misma ola, universo acreditado y preguntas compatibles. Cambio solo entre olas comparables consecutivas. Guardar discrepancias y datos no admitidos en informe de control. Históricos existentes no se certifican ni se eliminan sin informe de impacto.

### Lote 15/12
QSocial: propuestas canónicas conforme al diccionario vigente (quitar sufijo de consultora cuando la columna lo confirma; ECONO → ECONOMIA): GESTION_DESAPROBACION, ECONOMIA_SITUACION_PAIS_POSITIVA, ECONOMIA_SITUACION_PAIS_NEGATIVA. No equiparar GESTION_DESAPROBACION a una pregunta nacional estandarizada sin corroboración. Conservar id_serie QSocial/Dato de la semana y excluir de las series fechadas mientras falte publicación. Ningún cambio en N2 autorizado por este diagnóstico.

Mide: universo no informado. Pulso: mismo informe y universo documentado; pregunta literal de imagen no visible en edición de difusión, conservar reserva. ICC: ya representado; conciliar N1 y reemplazar referencia, no duplicar. RIAL fuera de opinión. La conciliación del lote está detenida por discrepancia de identidad en N1 detectada en lectura posterior.

**Aclaración posterior, 15/12:** la titular indicó que retiró el informe ICC por ubicación incorrecta. Se cancela la búsqueda adicional de esa ficha. Preservar la serie ICC ya publicada; no promover las seis filas N2 como sustitución de fuente hasta acreditar su vínculo documental. Continuar P2 con el resto del lote; la reserva ICC es específica, no un bloqueo general.

**Ratificación posterior, 15/12:** publicación original de QSocial acreditada por verificación visual de la titular, precisión mensual diciembre 2026. Se levanta únicamente la reserva temporal; se mantienen las demás reservas, el carácter retrospectivo enero–noviembre y la separación respecto de QMonitor. No completar día ni otorgar comparabilidad automática. El registro N1 todavía no se ha actualizado en esta intervención.
