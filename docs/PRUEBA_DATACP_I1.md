# Data CP — prueba I1 (15/12/2026)

Alcance autorizado: comprobar conectividad y estructura, sin cambios de datos publicados ni de bases maestras. Netlify: Build status Stopped confirmado por la titular en captura previa. Main de referencia: b08787925db473973ce58d771b281eba04699281.

## Evidencia

- Workflow de prueba: `.github/workflows/prueba-datacp.yml`, commit d37ba1132a1be187dc367a6920d5fd2f59200fc2.
- Ejecución [49599139058](https://github.com/IvannaVT/monitor-ar/actions/runs/49599139058), job 152737269847: éxito.
- Artefacto `prueba-datacp` (ID 16906849238, 19098 bytes; vence 22/12/2026 17:11 UTC).
- Ambos endpoints respondieron HTTP 200 tanto en JSON como CSV. JSON tiene claves headers, rows y total; el parser de prueba no admitió su estructura de filas. CSV recuperado y validado estructuralmente.

| Endpoint (base https://www.datacp.ar/api/congreso/export/) | Filas CSV | Campos relevantes |
| --- | ---: | --- |
| leyes-clave/resultados?format=csv | 817 | ley_id, camara, numero_acta, fecha, articulo, resultado_acta, afirmativos, negativos, abstenciones, ausentes, url_acta, tipo_acta |
| proyectos/serie?format=csv | 91 | periodo, camara, grupo_id, grupo, leyes, resoluciones, declaraciones, total, legisladores, bancas |

Fuentes primarias declaradas: HCDN/HCS; proveedor Data CP. Documentación pública: https://www.datacp.ar/congreso/como-voto y https://www.datacp.ar/congreso/que-propuso (CC BY 4.0). La validación estructural no acredita cada dato contra su acta.

## Límites y siguiente paso

Los CSV de esta prueba no contienen votos individuales ni expedientes detallados; el primero es una selección de leyes clave, el segundo una serie agregada. No calcular alineamiento CABA–Nación con estos dos archivos. Probar exportaciones de padrón, votos por legislador y listado de proyectos, con filtros explícitos y controles de cobertura; obtener originales oficiales para los casos relevantes. No atribuir votos ausentes, no confundir bloque con distrito, no deducir sanción por presentación. No inferir vigencia de bloque histórico a partir de padrón actual.

No hay cron ni publicación. No fusionar esta rama de prueba; integrar únicamente componentes consolidados y autorizados. Los artefactos son temporales, no conservación histórica definitiva.
