# E5 — Vista integrada de Economía y confianza

Autorización 15/12/2026: integrar propuesta visual aprobada en candidato, consolidar almacenamiento y automatización antes de publicar. La titular comunica además nuevos estudios a integrar; se mantiene circuito Claude N1/N2 con autorización y reporte incremental a ChatGPT, sin mezclar lotes. Data CP diferida.

Esta etapa reutiliza artefacto E4 sin nueva extracción. Build vigente y posterior inserción aislada de 11 tarjetas en copia _site/index.html, con CSS limitado al módulo. Mantener tarjetas oficiales IPC y confianza, gráficos existentes, resto de secciones y monitor LEG. Fuentes y metodología desplegables; subtítulo aprobado BCRA. No integrar datos candidatos en la rama principal ni en el build de producción. Sin cron, PR ni deploy. Artefacto de revisión temporal, no URL pública.

Bloqueos antes de habilitar almacenamiento permanente o automatización: licencia de redistribución y cotejo primario; repositorio público, no guardar originales restringidos ni confundir rama separada con almacenamiento privado. Definir depósito autorizado de originales y estado, controles de escritura, recuperación del último lote válido y promoción separada. No activar schedule en main sin autorización de publicación. Nuevos estudios se procesan por circuito documental independiente; P2 imagen–gestión permanece pendiente.

## Resultados E5 y E6 — 15/12/2026

- E5: https://github.com/IvannaVT/monitor-ar/actions/runs/49606907068 éxito, nueve pruebas del build existente y 11 tarjetas insertadas sin modificar el resto del index. Artefacto de revisión temporal; no despliegue.
- E4: se conservó el primer ZIP de originales y estado en una carpeta privada de Drive, separada de maestros; permisos de propietario verificados. No registrar IDs privados en repositorio público.
- E6: https://github.com/IvannaVT/monitor-ar/actions/runs/49608898629 éxito. Restauración verificable de E4, cero altas/revisiones del catálogo y cero consultas de detalle (sin novedades), archivo corrupto rechazado antes de llamar a API y candidato válido preservado. Las revisiones de períodos anteriores solo se detectan cuando se consulta el historial; falta programar esa comprobación. No hay cron ni respaldo automático a Drive; requiere mecanismo de autenticación y persistencia autorizado.
- UX adicional: toda explicación sobre la vista previa, procedencia, fechas, reservas y relación con indicadores existentes queda dentro de «Fuentes y criterios metodológicos», no en pantalla principal. Se conserva aviso breve de candidato para distinguir revisión de producción. Cambio en integrador: 80b8ea3258b4979eb98ed2884c0db898359439c4. Sin nueva descarga de proveedor necesaria para ese cambio.
