# Control de vigencias

`scripts/vigencias.py` lee el sitio ya generado y marca lo que quedó fuera de plazo. No modifica datos ni frena la publicación por un vencimiento.

| Contenido | Fuera de plazo cuando |
|---|---|
| IPC / IPCBA | pasó el 18 / 15 del mes en que debía publicarse el período siguiente |
| ICC / ICG | pasó la fecha esperada del período siguiente (día 28 / día 3) |
| Resultado fiscal | 45 días desde el cierre del mes siguiente al último disponible |
| Encuestas de imagen | 45 días sin ola nueva |
| ISN mensual | 30 días sin mes nuevo |
| Estado de las PASO | 7 días desde «sin constatar al dd/mm/aaaa» en `index.html` |

Los plazos son una propuesta inicial; se ajustan en `items()`. La página muestra «Datos sin actualización reciente» y el workflow diario mantiene un único issue «Datos fuera de plazo».

Límite: avisa que algo venció, no confirma que el dato siga siendo correcto ni que exista uno nuevo. No incluye la comparación base contra sitio.
