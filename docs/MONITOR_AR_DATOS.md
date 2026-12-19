# Monitor AR: datos y actualización

Monitor AR es independiente de Monitor LEG. Este procedimiento, scripts y controles se aplican únicamente a Monitor AR; no se modifican los datos, el diseño ni el generador de Monitor LEG.

## Antecedentes históricos (no son el estado vigente de las bases)

### Isasi-Burdman agosto 2026

Gestión de Javier Milei: 42% aprueba,48% desaprueba,10% no sabe. Fuente primaria: informe de agosto,página física3;Drive1Phw7mb5Dy9q7of8G-5wbfxUqy2lwxKgT. El maestro trazable ya contenía estas cifras. Se corrigen N2,las series GESTION/CROSS,las tablas estáticas yla interpretación que infería una suba deaprobación.

La corrección no certifica todas las demás cifras del JSON ni resuelve las discrepancias deimagen personal detectadas enlas bases heredadas. Imagen personal ygestión siguen siendo preguntas diferentes.

### Extracción oficial de inflación

scripts/extract_inflacion.py descarga la serie CSV oficial INDEC ydescubre el XLSX actual desde la página oficial IDECBA. Solo nivel general nacional yCABA;variación mensual publicada enambas fuentes,interanual publicada solo INDEC. No calcula acumulados ni interanuales ausentes.

Cada registro conserva territorio,base,período de referencia,URL,huella SHA256 yfila/celda deorigen. La fecha deconsulta yLast-Modified no se interpretan como fecha depublicación. Los originales se conservan porhuella.

El workflow inflacion-ar.yml se ejecuta diariamente a21UTC(18hArgentina),manualmente yante cambios relevantes enmain. Las PR ejecutan pruebas,sin descargar ni publicar datos. Se recupera el último artefacto exitoso para detectar revisiones operdida dedatos. Cambios deesquema,duplicados,huecos temporales oerrores bloquean lacarga. El workflow solo tiene permisos delectura;no modifica main ni losdatasets deSheets.

Salida: artefacto inflacion-oficial-ar coninflacion_oficial.json yoriginales,retenido90días enGitHubActions. Todos los registros salen pendientes deintegración al maestro ypublicable_monitor=false. No confundir extracción automática conpublicación automática:la promoción al maestro,el cotejo dehistóricos yla exportación al monitor son etapas posteriores. Una falla no reemplaza el último resultado válido.

Pruebas:python scripts/test_inflacion.py;python -m unittest discover -s tests -p test_monitor_ar.py. Dependencia:openpyxl3.1.5. No requiere API paga ni secretos adicionales.

### Nuevos informes de octubre

El26/10se auditaron14PDF directos y2provinciales enla carpeta deoctubre conocida. Ocho son nuevos respecto delcatálogo trazable;no significa ocho cargas realizadas hoy. Se registran pendientes,sin integrar cifras: PulsarUBA,CELAG,ZubanCórdoba,QSocialTerceraAlternativa,Analogías,PDMArgentina,GrupoFeedbackCórdoba ySiri&OrtegaMendoza.

Pulsar yPDMson compilaciones:identificar fuentes originales,no tratarlos como encuestas independientes.PDMcombina períodos2025–2026. Zuban declara1600casos,online,16–19octubre.CELAGdeclara2000casos presenciales.Siri declara400casos,núcleos urbanos Mendoza,muestreo noprobabilístico yexclusión deindecisos/abstencionistas:reservar inferencias.Estos datos son cribado textual,no auditoría completa de resultados.QSocial,Analogías yFeedback requieren revisión visual porfalta detexto recuperable.

No se añadieron valores deestos informes al maestro. Continúa en3267observaciones,3066habilitadas y201bloqueadas. Catálogo curado:318Drive+1referencia externa;4integrados,45parciales,246pendientes,23excluidos delrecorte.Fecha exacta pendiente314de319referencias.

### Circuito incremental (antecedente)

Informes originales → lote provisional porID/versión → dataset trazable → validación → maestro → vista analítica porfamilia/comparabilidad → exportación versionada → MonitorAR.

Procesar solo archivos nuevos/modificados.Reutilizar extracciones.No enviar bases completas aClaude.No cambiar valores manualmente envarias vistas.El monitor debeconsumir únicamente cifras habilitadas,con filtros adicionales decomparabilidad para series.Los archivos históricos no se suman al maestro sinconciliación.

## Gobernanza y publicación de imagen–gestión · 14/12/2026 (antecedente actualizado por V7)

Antecedente: el 14/12 se utilizaba publicación original acreditada como criterio. La decisión del 15/12 y los protocolos V7 del 16/12 lo sustituyen por el mes nominal acreditado del informe, sin exigir día exacto de publicación. La adenda V7 del 17/12 admite acreditar la misma edición/ola por una fuente periodística que identifique expresamente el mes nominal, aun sin PDF original. Ver [reglas metodológicas](REGLAS_METODOLOGICAS.md). La implementación integral de elegibilidad, identidad de ola, reservas y exclusión transversal sigue pendiente; no confundir reglas aprobadas con controles efectivamente implementados.

Circuito vigente a nivel técnico (ver también [actualización del 11/11](ACTUALIZACION-2026-11-11.md)):

```
Bases maestras y originales → extractos trazables → mapping y generador → JSON y trazabilidad → build validado → revisión → publicación autorizada
```

`scripts/build_radar_data.py` genera `data/radar_data.json` y `data/radar_trazabilidad.csv` desde los extractos de `data/bases/`, el histórico y `data/radar_mapping.json`. `scripts/pares_imagen_gestion.py` construye PARES desde `data/bases/nivel2_extracto_pares.tsv`. No editar el JSON a mano ni tratar los extractos como bases maestras. No duplicar registros para resolver un cambio de fecha.

Antes de una actualización, consultar la [hoja de ruta](HOJA_DE_RUTA.md) y la [bitácora](BITACORA_MONITOR_AR.md), identificar el lote y las autorizaciones, preservar originales y reservas. La implementación pendiente deberá compartir metadatos de mes nominal e identidad de ola entre las series, aplicar controles de universo y duplicados y documentar los cambios de cobertura. No trasladar estos cambios a otros módulos sin autorización.

Para una revisión técnica autorizada, trabajar en rama independiente y utilizar los controles existentes:

```bash
python3 scripts/build_radar_data.py --check
python3 -m unittest discover -s tests -p 'test_radar_data.py'
bash scripts/build_site.sh
```

Estos comandos son los controles versionados de referencia, no una constancia de ejecución en P1. La regeneración se realizará solo sobre el candidato tras corregir y validar la implementación. Las dos rutas de publicación versionadas (Pages y Netlify) utilizan el build común; verificar el resultado de CI y el Deploy Preview antes de una eventual fusión autorizada. No publicar en producción por el mero hecho de pasar los chequeos.

## Circuito operativo V7 — 16/12/2026

**Autoridades y fuentes:** Drive (originales disponibles y maestros vigentes N1/N2), medios periodísticos identificables (vía secundaria permanente de acreditación desde el 17/12), GitHub (reglas, código, hoja de ruta, bitácora), Netlify (validación y publicación del candidato autorizado). Las copias de contexto no sustituyen los maestros. La nomenclatura N1 = base_maestra_2026; N2 = nivel2_indicadores. Consultar encabezados vigentes y conciliar recuentos e IDs asociados antes y después de cada escritura. No publicar identificadores internos adicionales ni documentos restringidos en el repositorio público.

| Etapa | Responsable | Entregable/permiso |
| --- | --- | --- |
| Relevamiento secundario | GPT | Candidatos cotejados con N1/N2 en solo lectura. |
| Detección de originales, lunes 08:37 ART | Claude | Propuesta incremental sin escritura automática; incorpora las propuestas de GPT recibidas, incluidas fuentes periodísticas acreditadas aunque no haya PDF disponible. |
| Aprobación del lote | Ivanna | Altas, correcciones y mejoras de acreditación individualizadas. |
| Escritura y verificación | Claude | Solo celdas autorizadas; relectura, conciliación N1–N2, registro de diferencias. |
| Integración técnica | GPT | Extractos, mapping, generadores, JSON reproducible; rama y PR. |
| Validación | GPT | Antes/después, exclusiones, reservas, pruebas y un Deploy Preview por lote técnico completo. |
| Publicación | Ivanna → GPT | «Publicá», fusión si corresponde, comprobación online y cierre en bitácora. |

El horario de GPT se define en su tarea; esta sincronización no crea ni modifica automatizaciones. Claude puede intervenir técnicamente o GPT escribir en maestros solo por delegación expresa, sin superposición. Si no hay novedades, informar el corte, sin generar despliegues. Las auditorías documentales se concentran en Claude; las técnicas y metodológicas en GPT. Controles incrementales por lote y revisión selectiva trimestral (enero, abril, julio, octubre, trimestre previo), sin reprocesar todo el archivo.

### Fuentes secundarias acordadas (GPT)

**Actualización permanente V7 — 17/12/2026:** los medios periodísticos identificables que difundan resultados atribuidos explícitamente a una consultora son una vía admisible de acreditación y publicación, no solo una pista para buscar originales. Máximo MEDIA. Registrar URL, medio, fecha de difusión, consultora/producto, identidad de ola, mes nominal explícito con año, indicador, categoría, valor y unidad, junto con evidencia metodológica suficiente (pregunta, universo, denominador y método según requisitos aplicables). No confundir campo ni difusión con mes nominal. Ausencia de PDF sin otra reserva no bloquea por sí sola; contradicciones no resueltas o evidencia insuficiente sí bloquean. No exime continuidad, equivalencia, condiciones de pares ni autorización de publicación. La lista siguiente es de fuentes secundarias de monitoreo acordadas, no una lista cerrada de diarios autorizados.

- encuestas-argentinas.com
- radar.electolab.com
- datacp.ar
- argelecciones.netlify.app/radar-electoral
- azha2005.github.io/257arg
- neetipol.com/mileienx
- monitorargy.com
- mapadeladeuda.ar/brecha
- empresas.fund.ar

Evaluar la naturaleza de cada indicador; completar series existentes solo cuando proceda. Registrar acceso, fecha de consulta, enlace, fuente original identificada, mes nominal o pendiente, valor, pregunta/categoría, denominador y reserva cuando consten. Evidencia secundaria máxima MEDIA. No presentar como consultada una fuente inaccesible. Derivar originales localizados a Claude cuando estén disponibles. Si Claude no puede abrir el PDF, puede utilizar la evidencia periodística y la verificación documental realizada por GPT, registrando el acceso de cada responsable; no se exige doble inspección. No crear otra observación al recibir el original de una ola ya registrada.

### Contratos de transferencia (en chat/Project, no datos restringidos en GitHub)

**GPT → Claude:** corte; fuente/URL y fecha de consulta; consultora, producto y ola; mes nominal acreditado o pendiente; indicador, categoría, valor, unidad y evidencia; tipo de fuente (primaria o secundaria periodística), comparabilidad máxima MEDIA en secundaria, autor de la verificación y acceso directo o acreditación transferida; cotejo N1/N2 (rango y filas existentes); propuesta de alta/corrección/mejora de acreditación; duplicados, reservas y pendientes. No escribir automáticamente.

**Claude → GPT:** corte; última fila N1/N2; altas y correcciones verificadas con fila/ID/valor/fuente; para cada corrección, celda, antes/después y justificación; vínculo N1–N2 e identidad de ola/documentos fuente; duplicado y fila principal acreditada; reservas/exclusiones; series con continuidad acreditada, impacto esperado y decisiones pendientes. Distinguir verificaciones anteriores de nuevas lecturas. No afirmar escritura no ejecutada o no releída. GPT verifica el estado de maestros y reutiliza el cierre, sin repetir PDFs ya verificados.

### Producto y publicación

N1/N2 → extractos versionados → mapping → generadores → JSON y trazabilidad → pruebas → revisión visual y humana → autorización → producción. Priorizar Indicadores Generales, Imagen–Gestión, Social Listening, Gap SL–Encuestas, Hallazgo por mes y Proxy de intención de voto. No mezclar capas ni convertir el producto en un listado de informes. Hallazgos como hipótesis explicativas, no causalidad probada.

Los permisos son diferenciados: escritura en bases, modificación técnica, rama/PR, fusión y publicación. No fusionar si ello activa producción sin «Publicá». Antes de push o PR, comprobar disparadores. En cambios solo documentales, evitar builds de Netlify con el marcador [skip netlify] tanto en el mensaje de commit como en el título de PR (mecanismo documentado por Netlify); Pages puede ejecutar CI de PR sin publicar. No modificar workflows o configuración de despliegue por esta regla ni usar agentes de Netlify. Revisar el diff de documentos en GitHub, sin preview del sitio. Las configuraciones externas al repositorio deben verificarse cuando exista acceso; no afirmar su estado por inferencia.


### Contrato incremental de identidad y estados (17/12/2026)
- N2 AF:AH: estado_fila, duplicado_de, id_registro. Leer las tres columnas junto con el número físico de fila en cada extracción. Las filas nuevas deben recibir un identificador inmutable único y estado explícito; nunca reutilizar uno anterior.
- `data/bases/nivel2_estado_filas.tsv` es el extracto estructurado de esa lectura, no una lista de exclusiones mantenida manualmente: fila, id_registro, estado_fila, duplicado_de. Todos los extractos N2 contienen id_registro, y el filtro compartido `scripts/estado_n2.py` falla si falta, si diverge de la fila, si el estado es desconocido o si la referencia es inválida. El estado técnico de validación preexistente en el extracto Radar sigue separado.
- El diccionario `familias_id_informe` fija 13 prefijos canónicos correspondientes a 14 grupos (Pulso tiene dos equivalencias); no agrega autorizaciones para unir productos o series metodológicamente incompatibles. En el corte N2 2677 la relectura verifica 389 renombres previstos. Claude ejecuta los renombres tras recibir el precontrol; GPT regenera extractos, mapping y JSON una única vez después del cierre.
- Contrato 18/12: aplicar §4 y §8. La proyección completa `data/bases/nivel2_identidades.tsv` debe provenir de la misma lectura final que `nivel2_estado_filas.tsv`, con fila, identidad, estado, referencias, campos de la clave ampliada (incluidos año/mes del dato) y archivo de origen. `scripts/check_colisiones_n2.py` bloquea la generación si falta el extracto, no coincide con AF:AH o existen claves repetidas `ok` sin resolución acreditada; no tomar el subconjunto del Radar como maestro. La verificación de identidad no reemplaza los controles de comparabilidad. Al obtener original se preserva la fuente secundaria como respaldo dentro del mismo registro, sin nueva fila.
- No abrir un Deploy Preview intermedio entre la preparación técnica y el renombre. El candidato final requiere relectura N1/N2, regeneración, pruebas completas y autorización independiente de publicación.

- Cierre 18/12: lectura N2 modificada 17:44:23Z, 2.676 registros, 2.618 ok, 45 confirmados, 13 posibles. Cero colisiones por clave ampliada. El gráfico especial de economía QMonitor debe usar `radar_mapping.json → qmonitor_economia` y filas de N2, no el archivo histórico `qmonitor_economia_publicada.json`; este último conserva sólo antecedente. Cierre posterior 18/12: extractos AF:AH e identidades releídos en N2 2703 (2.702 observaciones: 2.644 ok, 45 confirmadas y 13 posibles). Los cortes secundarios 2319–2328 se muestran con los meses aprobados, diciembre con † por difusión e identidad indirecta y enero con * por excepción sin publicación acreditada. Se incorporan 2702–2703, junio 2026, 18/41, MEDIA (N1 436, PDF reproducido, p.74 leído por GPT). Febrero 2026 recuperado 31/37, misma observación 2327–2328. Las demás altas 2678–2701 solo se incluyen en el control completo de estados e identidades, no en resultados del producto. No incluir 2329–2334 ni convertir sus candidatos principales en duplicados.

## Congreso 2027 (módulo independiente autorizado 19/12/2026)
Fuentes y validaciones en `scripts/elecciones_2027.js`; instantánea base validada `data/congreso_2027.json`; mapas derivados de Georef/IGN `data/congreso_2027_mapa.json`. No modifica radar_data ni maestros de encuestas. La consulta de API se ejecuta al abrir la sección y mediante actualización manual, sin push ni despliegue. Si falla la red o la conciliación, se conserva el último corte válido en sesión y se muestra el aviso; el corte guardado es referencia para comparación de cambios netos por bloque. No registra un historial compartido todavía. Antes del 10/12/2027 debe redefinirse el corte preelectoral. Prueba: `node tests/test_elecciones_2027.js`.

## CABA — lote puntual del 19/12/2026
El archivo `data/caba_data.json` preserva el histórico del Preview #127 y amplía su estructura con el extracto N2 conciliado `data/bases/nivel2_extracto_caba.tsv`. Regenerar con `python scripts/build_caba_update.py` tras controlar toda N2; el script no modifica el radar nacional. Las mediciones de imagen DC de septiembre y noviembre permanecen separadas (falta octubre); no se publican cambios longitudinales. El potencial electoral de outsiders se conserva separado de escenarios electorales, Aresco julio con reserva de instrumento y prensa. El extracto de alcance CABA no autoriza sumar fuentes ni categorías. 
