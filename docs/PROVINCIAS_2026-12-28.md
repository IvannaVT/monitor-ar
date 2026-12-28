# Provincias — corte 28/12/2026

Vista puntual en Territorio, fuera de las series de Monitor AR. El extracto de
fichas y observaciones (`data/bases/provincias_lote_2026-12-28.json`) corresponde
a lectura de N1/N2 del 28/12/2026: N1 525, 526, 533; N2 3035–3053 y 3146–3162.
Los dos extractos de identidad y estado avanzan de 3133 a 3171 (incluyen las
filas ajenas al módulo, sin incorporarlas a series). No se escribe en Drive.

`data/jurisdiccion_canon.json` es una tabla derivada, explícita y ampliable.
No modifica jurisdicción, universo, ni clave de colisiones. CABA se conserva
como distrito de primer nivel; PBA (GBA) es aglomerado. Las variantes con PBA
explícito se mapean a Buenos Aires, municipio. Con autorización de Ivanna del
28/12 se resolvieron expresamente seis municipios de la medición
CBGLOBALDATA_2026_11_FEDERAL, N2 1644–1649: Formosa (Capital) → Formosa;
Puerto Madryn → Chubut; San Fernando del Valle de Catamarca → Catamarca;
Resistencia → Chaco; La Rioja (Capital) → La Rioja; La Plata → Buenos Aires.
Todos tienen ámbito municipio; ninguno representa a toda la provincia. No se
generan tarjetas nuevas a partir de esas equivalencias. Permanecen sin mapear
dos etiquetas agregadas/ambiguas (12 filas): ranking multijurisdiccional
(10) y «Otra provincia» (2). El reporte distingue exclusiones y no mapeadas.
Los cortes zonales del ICG y los subíndices ICC regionales se excluyen por
ID y categoría, aunque la jurisdicción literal coincida con una provincia.

`node scripts/build_provincias.js` genera los datos públicos y el reporte.
`--check` falla si las salidas difieren; `node tests/test_provincias.js` prueba
la separación de ámbitos, las categorías de Chubut y el render. El build conserva
los controles generales. Las 36 observaciones de Provincias pasan por el control
de indicadores, sin agregarlas al extracto del Radar. Con autorización del
28/12 se registraron en el backlog siete IDs previos del lote 27/12, cuya
equivalencia ya estaba definida por el sinónimo VOTO_PRES → VOTO_PRESIDENTE:
VOTO_PRES_CAND_MASSA, VOTO_PRES_CAND_MACRI, VOTO_PRES_CAND_VILLARRUEL,
VOTO_PRES_CAND_SCHIARETTI, VOTO_PRES_CAND_OTROS, VOTO_PRES_MDZ_MILEI y
VOTO_PRES_MDZ_OTRO. Se verificó el control de indicadores sobre ambos extractos
sin colisiones por normalización. No se cambia ningún ID de N2 ni se encadenan series.

Solo se visualizan las mediciones explícitamente seleccionadas: no se generan
tarjetas automáticas a partir de una jurisdicción mapeada. Los datos de Santa Fe
y Gran Mendoza (lote 27/12) conservan trazabilidad en el Radar, pero se muestran
solo en Territorio. No se crea una serie hasta acreditar tres mediciones
consecutivas equivalentes en consultora, producto, pregunta, universo y ola.

Chubut: evaluación de gestión (seis categorías, no aprobación), acuerdo con
el modelo económico y escenario electoral. Ivanna autorizó el 28/12/2026
dos sumas derivadas, separadas de las seis respuestas originales: Muy buena +
Buena = 9,4 + 23 = 32,4% (N2 3146 + 3147); Mala + Muy mala = 24,5 + 19,4 = 43,9%
(N2 3149 + 3150). No se crea una observación N2, no se completa por diferencia
y no se incorpora a aprobación/desaprobación. El margen de error de una
muestra no probabilística es referencial.
Mendoza y Santa Fe: comparabilidad BAJA, sin comparación ni extrapolación.

## Decisiones de corte confirmadas el 28/12/2026

- Ivanna confirmó diciembre de 2026 como mes nominal de Enter Rosemblat y
  Minería en Foco. Registro de decisión para la próxima actualización analítica;
  no modifica las bases de Drive ni incorpora datos de esos estudios a Provincias.
- Continúa modo preparación: sin PR ni publicación hasta una instrucción
  expresa de Ivanna (`Publicá`).
