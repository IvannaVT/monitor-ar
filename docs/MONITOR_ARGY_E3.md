# E3 — Monitor Argy: conservación incremental (15/12/2026)

Alcance: aprobado por la titular tras I2/L1; Data CP y Legiscaba diferidos. Netlify detenido según última captura; main estable, sin PR ni publicación. P2 imagen–gestión es independiente. E1 comprobó 13 series en https://github.com/IvannaVT/monitor-ar/actions/runs/49597996304. L1 comprobó acceso a sesiones y expediente oficial; retomar luego. Fundar pendiente de descarga; no bloquea E3.

## Candidato
- Una consulta de catálogo, 13 IDs; actividad (4), pobreza/indigencia/nowcast (3), crédito (4), IPC (2 solo control, no sustituir INDEC).
- Historial de últimas observaciones obtenidas desde el inicio del seguimiento; no equivale a historia completa de cada serie. Sin interpolar períodos omitidos. Una revisión del último período conserva anterior/nuevo y evidencia. Cambios de definición o retrocesos se bloquean. Original por SHA-256; reproducción sin cambios no añade eventos.
- Fecha del período, generación del proveedor y consulta son campos distintos; publicación original queda null hasta acreditación. Nowcast: semestre móvil, estimación; pobreza oficial: EPH, 31 aglomerados urbanos; crédito real: cálculo vía proveedor. Mostrar fuente original y Monitor Argy. Precisión íntegra en datos, redondeo solo visual.
- Pruebas con fixtures sintéticos y extracción real. Artefacto temporal de 30 días; no existe aún un histórico permanente en GitHub. Antes de activar cron, definir rama exclusiva de datos con permisos de escritura limitados, política de retención de originales y promoción autorizada. Verificar licencia y evidencia primaria; no hacer públicos los candidatos.
- Frecuencia objetivo días hábiles 18 h Argentina, aún no activa. GitHub Actions read-only en rama de implementación, sin efectos sobre producción. No usar Netlify hasta validación final. Mantener IPC oficial y UTDT vigentes.
- Próxima etapa: preview de Economía y confianza, controles primarios y mecanismo de persistencia/publicación separado del build; luego Monitor LEG. No fusionar antes de pruebas y autorización.
