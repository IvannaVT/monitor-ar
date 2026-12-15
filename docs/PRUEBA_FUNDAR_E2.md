# Fundar — diagnóstico E2 (15/12/2026)

La extracción directa de los cuatro índices es independiente de Monitor Argy y no bloquea Economía y confianza. E1 falló por timeout del evento de descarga después de resolver la instalación del navegador. Se conserva el CSV aportado del 14/12/2026 y la validación local previa; no se presenta como descarga automática.

E2: commit 20b867b1921b62b0810282c60d7987b0522bd66c; ejecución https://github.com/IvannaVT/monitor-ar/actions/runs/49613809699. Se verifica la preparación del sitio público (estado de red y botón, recursos públicos, errores del navegador) antes de intentar una sola descarga CSV. Si falla, conservar diagnóstico; no adivinar endpoints ni eludir restricciones. Si se recupera CSV, validar cuatro columnas, unicidad temporal, escala 0–100, filas completas y huella. Sin cron ni publicación.

Fuente oficial: https://fund.ar/termometro-cambiario/ enlaza https://dolar.fund.ar/. Fundar declara CC BY-NC-ND 4.0 en su página institucional; comprobar condiciones específicas de redistribución de datos y visualización antes de publicar. Preservar atribución y valores sin modificación. La fecha de observación no equivale a publicación. Mantener Netlify detenido; main no se toca.
