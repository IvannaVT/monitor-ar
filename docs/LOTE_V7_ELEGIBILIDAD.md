# V7 — lote aislado de normalización (16/12/2026)

Base: 9537e1cc42cde730aaf0892061083d77159f6f6c. No publicación. Se recupera del P2 el enfoque de admisión individual, universo, identidad y colisión; el nuevo contrato exige evidencia explícita de orden, instrumento, pregunta, denominador, metodología y mes nominal. No se copia la captura anterior ni se promueve su mapping. No se certifican valores históricos por coincidencia. Los campos faltantes no se completan por inferencia.

Archivos nuevos: scripts/opinion_v7.py (motor), scripts/auditar_opinion_v7.py (diagnóstico de mapping vigente, sin escritura), tests/test_opinion_v7.py (casos sintéticos). Ejecutar python -m unittest discover -s tests -p test_opinion_v7.py y python scripts/auditar_opinion_v7.py.

Pendiente: normalizar metadatos de la captura y cierres, acreditar inventario completo y orden de olas, revisar reservas, aplicar mismo filtro a generadores y superficies; no se modifica el producto ni se autoriza retiro. La excepción Pulso no dispensa continuidad ni habilita pares por sí sola. Proyección 2478/2525 requiere cotejo. El diagnóstico no acredita elegibilidad real. No abrir PR ni promover sin revisión de Ivanna.
