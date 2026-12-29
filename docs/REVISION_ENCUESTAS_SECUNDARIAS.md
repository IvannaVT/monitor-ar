# Revisión semanal de encuestas secundarias

Detecta encuestas nuevas de [encuestas-argentinas.com](https://encuestas-argentinas.com/encuestas/)
y las compara con los extractos N1/N2 del repositorio. **Propone; no carga ni publica.**

- Alcance: Territorio (Córdoba, Tucumán, Entre Ríos y Catamarca) y voto nacional
  (espacio, candidato y balotaje) con campo desde octubre de 2026.
- El sitio no ofrece API: la lectura la hace Claude y la vuelca en una captura de texto.
  El formato está en la cabecera de `scripts/revisar_encuestas_secundarias.py`.
- Estados: `EN BASE` (misma consultora, tipo de voto y campo), `FALTA EL VOTO`
  (el informe está, sin esa intención de voto), `REVISAR` (no se puede acreditar la ola)
  y `NUEVA`.
- El mes nominal no se infiere del campo. El enlace del agregador suele llevar a una
  publicación de @_EncuestAR_ en X, no al original de la consultora.
- No se usan los promedios del sitio.

Controles: `python tests/test_revisar_encuestas.py`.
