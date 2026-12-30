# Control de vigencias

Los plazos son umbrales operativos, no fechas oficiales de difusión. El aviso no confirma que el dato siga siendo correcto ni que exista uno nuevo. No modifica N1/N2, no bloquea la publicación por un vencimiento y no compara base contra sitio. Se activa el día siguiente al vencimiento indicado, con fecha de Buenos Aires.

| Contenido | Fuera de plazo cuando |
|---|---|
| IPC / IPCBA | pasó el 18 / 15 del mes en que debía publicarse el período siguiente |
| ICC / ICG | pasó el día 28 del período esperado (ICC) / el día 3 del mes posterior al período esperado (ICG) |
| Resultado fiscal | pasó el día 25 del mes en que se espera la difusión del período siguiente (dos meses después del último período completo) |
| Encuestas de imagen | 45 días desde el cierre del último mes con ola de imagen |
| ISN mensual | 30 días desde el cierre del último mes con ISN; no abarca toda la conversación digital |
| Estado de las PASO | 7 días desde la última revisión documentada, no desde una constatación oficial inferida |

El plazo fiscal y la revisión de PASO se parametrizan en data/vigencias_config.json. Los restantes se conservan en items() de scripts/vigencias.py; si hay calendario oficial acreditado, tendrá prioridad cuando se implemente su lectura. No se cambian meses nominales ni series.

La construcción genera data/vigencias.json a partir del mismo radar servido y del respaldo fiscal. En el navegador se concilia el aviso fiscal con el último período completo de la API que ya validó indicadores_api.js (ambos resultados informados, sin confundir filas vacías con una publicación). Si falla la consulta, se conserva el último dato validado o el respaldo. No se sustituye el ICG del radar con el histórico por API. La indicación sobre PASO se genera desde la fecha de revisión y el estado expresamente registrados, sin interpretar una frase del HTML ni afirmar que se consultó el BO.

El workflow diario 09:45 ART conserva un único issue «Datos fuera de plazo» sobre el corte publicado/respaldo; puede persistir hasta la próxima renovación oficial del respaldo aunque el lector ya reciba un dato fiscal más reciente en su sesión. Las pruebas no certifican la existencia de nuevas mediciones ni la situación legal de PASO.
