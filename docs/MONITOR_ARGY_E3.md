# E3 — Monitor Argy: conservación incremental (15/12/2026)

Alcance: aprobado por la titular tras I2/L1; Data CP y Legiscaba diferidos. Netlify detenido según última captura; main estable, sin PR ni publicación. P2 imagen–gestión es independiente. E1 comprobó 13 series en https://github.com/IvannaVT/monitor-ar/actions/runs/49597996304. L1 comprobó acceso a sesiones y expediente oficial; retomar luego. Fundar pendiente de descarga; no bloquea E3.

## Candidato
- Una consulta de catálogo, 13 IDs; actividad (4), pobreza/indigencia/nowcast (3), crédito (4), IPC (2 solo control, no sustituir INDEC).
- Historial de últimas observaciones obtenidas desde el inicio del seguimiento; no equivale a historia completa de cada serie. Sin interpolar períodos omitidos. Una revisión del último período conserva anterior/nuevo y evidencia. Cambios de definición o retrocesos se bloquean. Original por SHA-256; reproducción sin cambios no añade eventos.
- Fecha del período, generación del proveedor y consulta son campos distintos; publicación original queda null hasta acreditación. Nowcast: semestre móvil, estimación; pobreza oficial: EPH, 31 aglomerados urbanos; crédito real: cálculo vía proveedor. Mostrar fuente original y Monitor Argy. Precisión íntegra en datos, redondeo solo visual.
- Pruebas con fixtures sintéticos y extracción real. Artefacto temporal de 30 días; no existe aún un histórico permanente en GitHub. Antes de activar cron, definir rama exclusiva de datos con permisos de escritura limitados, política de retención de originales y promoción autorizada. Verificar licencia y evidencia primaria; no hacer públicos los candidatos.
- Frecuencia objetivo días hábiles 18 h Argentina, aún no activa. GitHub Actions read-only en rama de implementación, sin efectos sobre producción. No usar Netlify hasta validación final. Mantener IPC oficial y UTDT vigentes.
- Próxima etapa: preview de Economía y confianza, controles primarios y mecanismo de persistencia/publicación separado del build; luego Monitor LEG. No fusionar antes de pruebas y autorización.

## Resultado verificado

- Commit de implementación: b044912a76f5e24f433442be2e11375446df00d2.
- GitHub Actions: https://github.com/IvannaVT/monitor-ar/actions/runs/49602447098, job 152749169358, éxito. Doce pruebas unitarias aprobadas; extracción real: 13 altas iniciales; repetición del mismo catálogo: 0 eventos y estado idéntico byte a byte. Revisiones y períodos nuevos fueron probados con fixtures sintéticos, no con revisiones reales todavía.
- Artefacto monitor-argy-candidato ID 16908799968, vence 14/01/2027 17:27:05 UTC. Incluye estado y original por huella.
- Main comprobado sin cambios: b08787925db473973ce58d771b281eba04699281. No se habilitó cron ni escritura de GitHub Actions. No se alteró interfaz pública ni se abrió PR.

## E4 — Tendencias y presentación (15/12/2026)

- Aprobado: flechas de variación respecto de período anterior comparable, magnitud en p.p., color según dirección económica y neutralidad para crédito y tasa. Huecos sin interpolación. Minigráficos de observaciones reales.
- Primera ejecución E4 detectó diferencias en el objeto fuente del catálogo y detalle; se corrigió el control para exigir coincidencia de campos comunes, admitiendo metadata adicional del detalle, con originales por SHA-256. Se recuperaron 11 de 11 series visibles; diez pruebas unitarias aprobadas. IPC de control excluido de las tarjetas.
- Decisión UX explícita de la titular: no mencionar Monitor Argy en pantalla principal; fuente y metodología detrás de enlaces desplegables, preservando atribución. Subtítulo autorizado: «BCRA · variaciones reales calculadas». No afirmar que el intermediario es fuente propia de Monitor AR. Identificación de estimación y unidad visible cuando corresponda.
- Candidato con cambios UX: commit be900165cd1f401e4da26742c2a0899127fc3aa7, ejecución https://github.com/IvannaVT/monitor-ar/actions/runs/49605511095 completada con éxito. Vista independiente, no integrada en index.html. Main sin cambios (b08787925db473973ce58d771b281eba04699281); sin cron ni producción. Cotejo primario, licencia y almacenamiento permanente siguen pendientes.
