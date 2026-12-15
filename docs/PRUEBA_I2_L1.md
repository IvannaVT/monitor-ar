# I2 + L1 — 15/12/2026

Lote experimental autorizado; consulta de reglas, hoja de ruta y bitácora previa. Netlify detenido según última captura de la titular. Main de referencia b08787925db473973ce58d771b281eba04699281. Rama independiente, sin PR, cron ni publicación.

- Workflow: .github/workflows/prueba-parlamentaria.yml; commit c0e3a18cece52860ef263ad2dcc680b01d540d09.
- Ejecución: https://github.com/IvannaVT/monitor-ar/actions/runs/49600522438.
- L1: job 152742246099 completado exitosamente. Artefacto prueba-legislatura-l1, ID 16907094617, vence 22/12/2026 17:18:13 UTC.
- Sesión 85-2026 del 10/12: 60 registros de asistencia, 59 presentes y uno ausente con aviso; siete bloques; 64 registros de sanciones. Página oficial indica ausencia de votaciones nominales registradas en la sesión; no inferir votos de asistencia.
- Expediente 3084-J-2026 (financiamiento Belgrano Sur): identidad y acceso comprobados; movimiento del 14/12/2026, sancionado esperando comunicación/recepción. No equivale a promulgación. El texto capturado del movimiento incluye etiquetas de navegación: depurar selector antes de integrar. Fuente https://parlamentaria.legislatura.gob.ar/pages/expediente.aspx?id=142696.
- I2: prueba de rutas candidatas para padrón, votos de leyes clave por legislador y detalle de proyectos. En ejecución al cierre de esta anotación; no asumir conectividad o cobertura hasta leer resultados.

No se ha probado aún la búsqueda avanzada masiva de expedientes ni la extracción de votaciones nominales de otras sesiones. Las fuentes se guardan en artefactos temporales; no constituyen histórico permanente ni datasets publicables. La muestra seleccionada es una prueba técnica, no una certificación de cobertura.

## Cierre de la ejecución I2

Job 152742245520 completado con fallo parcial controlado: padrón HTTP 200 en `legisladores/padron?format=csv`, 2.264 filas históricas y activas, con ID, cámara, provincia (incluye CABA), bloque, inicio/fin de mandato y activo. `leyes-clave/por-legislador?format=csv` y `proyectos/listado?format=csv` respondieron HTTP 200 con CSV, pero superaron el límite de 8 MB; no se recuperó ni validó su estructura completa. Las otras dos rutas candidatas devolvieron 404. Siguiente: acreditar filtros de la API, restringir período/territorio cuando proceda y verificar cobertura; no descargar el universo completo repetidamente. No interpretar los 2.264 registros como legisladores actuales ni como personas únicas. Artefactos temporales: prueba-datacp-i2 (ID 16909700125, vence 2026-12-22T17:18:35Z); prueba-legislatura-l1 (ID 16907094617, vence 2026-12-22T17:18:13Z).
