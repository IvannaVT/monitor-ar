# Población por jurisdicción (Territorio)

- Pedido de Ivanna, 29/12/2026: mostrar al final de Territorio la población de cada jurisdicción, vía API, como referencia de su peso.
- Fuente: INDEC, Censo 2022, resultados definitivos, vía `https://api.argentinadatos.com/v1/censo/2022/poblacion`. Se consulta al abrir Territorio.
- Respaldo: `data/poblacion_censo2022.json` (id, nombre y población de la respuesta del 29/12/2026).
- Peso = población de la jurisdicción / total del país. Es población total: incluye menores y personas no habilitadas para votar. No es padrón.
- Controles antes de mostrar: 24 jurisdicciones por código INDEC, sin repetidos, enteros positivos y suma igual al total. Si la respuesta falla, queda el respaldo.
- El tablero dashboard.argentinadatos.com/territorio muestra otra serie: estimaciones 2022 publicadas en datos.gob.ar (total 46,23 M; Buenos Aires 38,66%). Se usa el censo porque es el conteo definitivo y lo sirve la API de ArgentinaDatos.
