"""Render reviewed records using the visual structure of the supplied artifact."""
import re
from html import escape as e


def render_monitor(d):
    sources = d['fuentes']
    date = '/'.join(reversed(d['corte'].split('-')))

    def origen(key):
        return {'prensa':'Prensa','actor':'Actor'}.get(sources[key].get('clase'),'Oficial')

    def refs(row, etiquetas=None):
        return ' · '.join(f'<a href="{e(sources[s]["url"], quote=True)}">{e((etiquetas or {}).get(s, sources[s]["etiqueta"]))}</a> ({origen(s)} · consulta {e(sources[s]["consultada"])})' for s in row['fuentes'])

    def tile(title, text, color, evidence, extra='', cls=''):
        return f'<div class="mtile mtile-{color}{cls}"><div class="tl">{e(title)}</div>{text}{extra}<small class="sources">{refs(evidence)}</small></div>'

    def record_tile(row):
        extra = ''
        if 'etapa' in row:
            extra = f'<p><strong>{e(row["etapa"])}</strong> · Verificado el {e(row["fecha_verificada"])}</p>'
        if 'palabras_clave' in row:
            words = ''.join(f'<span class="kw kw-yellow">{e(word)}</span>' for word in row['palabras_clave'])
            extra = f'<p class="debate"><strong>{e(row["alcance_debate"])}:</strong><br>{words}<small class="sources">{refs({"fuentes":row["fuentes_debate"]})}</small></p>'
        return tile(row['titulo'], e(row['texto']), row['tipo'], row, extra)

    def section(number, anchor, title, content):
        return f'<section id="{anchor}" aria-labelledby="{anchor}-titulo"><div class="section-heading"><h2 id="{anchor}-titulo">{e(title)}</h2><a class="back-top" href="#inicio">↑ Volver arriba</a></div>{content}<div class="section-end"><a class="back-top" href="#inicio">↑ Volver arriba</a></div></section>'

    def panel(anchor, title, content):
        return f'<dialog id="{anchor}" class="utility-panel" aria-labelledby="{anchor}-titulo"><div class="panel-heading"><h2 id="{anchor}-titulo">{e(title)}</h2><button type="button" class="panel-close" onclick="cerrarPanel(\'{anchor}\')">Cerrar ×</button></div><div class="panel-content">{content}</div><a class="back-top" href="#inicio" onclick="cerrarPanel(\'{anchor}\')">↑ Volver arriba</a></dialog>'

    def fecha_orden(row):
        # Fecha documentada del hecho o hito, no fecha de consulta. Sin fecha, al final.
        return row.get('fecha_hito') or row.get('fecha') or ''

    def cronologico(rows):
        return sorted(rows, key=fecha_orden, reverse=True)

    def group(rows):
        return '<div class="mosaico">'+''.join(map(record_tile, cronologico(rows)))+'</div>'

    body = f'<header id="inicio" tabindex="-1"><div class="header-top"><div class="kicker">Presupuesto CABA 2027 · Seguimiento legislativo y de medios</div><div class="header-tools"><nav class="header-links" aria-label="Agenda y rondas ministeriales"><a href="#agenda" data-panel="agenda" aria-haspopup="dialog" aria-controls="agenda">Agenda Legislativa</a><a href="#rondas" data-panel="rondas" aria-haspopup="dialog" aria-controls="rondas">Rondas ministeriales</a></nav><div class="theme-switch" role="group" aria-label="Apariencia"><button type="button" data-theme-choice="light" aria-pressed="false" onclick="setTheme(\'light\')">Claro</button><button type="button" data-theme-choice="dark" aria-pressed="true" onclick="setTheme(\'dark\')">Oscuro azul</button></div></div></div><h1>Monitor Legislativo Porteño | Presupuesto 2027 y medios</h1><p class="meta">Implementación presupuestaria, seguimiento legislativo y repercusiones.</p><div class="meta">Corte de información: <span class="corte">⏱ {date} {e(d["hora_corte"])} ART</span></div></header>'
    lineas = ''.join(f'<li>{e(linea)}</li>' for linea in d['resumen'])
    body += f'<section id="resumen" class="aviso-top"><h2>Resumen en 30 segundos</h2><ul>{lineas}</ul><button id="copiar" type="button">Copiar resumen</button> <small>{refs({"fuentes":d.get("resumen_fuentes",["resultado","leg_sesion","exp3084","sesion09dic","cierre10dic","exp2961dic","exp2783dic"])})}</small><span id="copia-estado" role="status"></span></section>'
    nav = [('presupuesto', 'Presupuesto 2027'), ('seguimiento', 'Seguimiento'), ('medios', 'Repercusiones'), ('posiciones', 'Posiciones'), ('archivo', 'Antecedentes')]
    body += '<nav class="nav-interna">'+''.join(f'<a href="#{anchor}">{label}</a>' for anchor,label in nav)+'</nav>'
    paquete = [r for r in d['seguimiento_sesion'] if any(f'Ley {n}' in r['titulo'] for n in range(7019,7023))]
    body += section(1,'presupuesto','Presupuesto 2027 y paquete fiscal',group(paquete))
    body += section(2,'seguimiento','Seguimiento legislativo',group([r for r in d['seguimiento_sesion'] if r not in paquete]))
    body += section(1,'medios','Repercusiones en medios · diciembre',group(sorted(d['lecturas'], key=lambda r: r['fecha'], reverse=True)))
    filas = ''.join('<tr>'+''.join(f'<td data-label="{label}">{e(value)}</td>' for label,value in zip(('Bloque','Tema','Posición expresada'),row))+'</tr>' for row in d['posturas'])
    matriz = '<div class="table-wrap"><table><caption>Declaraciones en el recinto · 3/12</caption><thead><tr><th>Bloque</th><th>Tema</th><th>Posición expresada</th></tr></thead><tbody>'+filas+'</tbody></table></div>'
    enlaces_posiciones = refs(d['posiciones_sesion'], {'resultado': 'Declaraciones de los bloques — incluidas en el comunicado institucional sobre Patentes y ABL'})
    enlaces_votacion = refs({'fuentes':['leg_sesion']}, {'leg_sesion': 'Resultado de las votaciones — registro parlamentario de la sesión del 3/12'})
    body += section(2,'posiciones','Posiciones y acuerdos legislativos',matriz+enlaces_posiciones+' · '+enlaces_votacion)
    span = [r['fecha'] for r in d['preguntas_bloques']]
    desde, hasta = ('/'.join(reversed(f.split('-')[1:])) for f in (min(span), max(span)))
    relevados = {r['filtro'] for r in d['preguntas_bloques']}
    faltantes = [b['titulo'] for b in d['bloques'] if b['filtro'] not in relevados]
    sin_relevar = (' Sin posiciones relevadas en esta tabla para ' + ', '.join(faltantes) + '.') if faltantes else ''
    questions = f'<p class="section-note">{len(span)} planteos registrados entre el {desde} y el {hasta}. Cobertura: {", ".join(sorted(relevados))}.{sin_relevar} Orden: más recientes primero.</p><div class="filtros" role="group" aria-label="Filtrar posiciones por bloque">'
    campos = [('bloque', 'Bloque', sorted(relevados)), ('tema', 'Tema', sorted({r['tema'] for r in d['preguntas_bloques']})), ('origen', 'Fuente', sorted({origen(k) for r in d['preguntas_bloques'] for k in r['fuentes']}))]
    for key,label,values in campos:
        opciones = ''.join(f'<option>{e(value)}</option>' for value in values)
        questions += f'<label>{label} <select data-filtro="{key}"><option value="">Todos</option>{opciones}</select></label>'
    questions += '<button type="button" id="limpiar">Limpiar filtros</button><span role="status" id="coincidencias"></span>'
    questions += '</div><div class="table-wrap"><table id="tabla-bloques"><thead><tr>'+''.join(f'<th scope="col">{x}</th>' for x in ['Bloque','Actor','Tema','Pregunta / reclamo','Fecha','Fuente'])+'</tr></thead><tbody>'
    for row in sorted(d['preguntas_bloques'], key=lambda r: r['fecha'], reverse=True):
        label = e(row['filtro'])
        if row['filtro'] in ['LLA','FxBA','CD']: label = f'<span class="badge-{row["filtro"].lower()}">{label}</span>'
        fecha = '/'.join(reversed(row['fecha'].split('-')[1:]))
        if row['fuentes']==['fxba']: fecha+=' · consulta'
        if row['fuentes']==['docentes_prensa']: fecha+=' · cobertura'
        values=[label,e(row['actor']),e(row['tema']),e(row['texto']),fecha,refs(row)]
        cells=''.join(f'<td data-label="{key}"><div>{value}</div></td>' for key,value in zip(['Bloque','Actor','Tema','Planteo','Fecha','Fuente'],values))
        questions+=f'<tr data-bloque="{e(row["filtro"])}" data-tema="{e(row["tema"])}" data-origen="{e("|".join(origen(k) for k in row["fuentes"]))}">{cells}</tr>'
    questions+='</tbody></table></div>'
    resumen = f'Ver los {len(span)} planteos · {desde} al {hasta}'
    body += panel('planteos','Preguntas y reclamos anteriores al 3/12',questions)

    def fila_archivo(tema, enlace):
        return f'<tr><td data-label="Tema">{e(tema)}</td><td data-label="Fuente o consulta">{enlace}</td></tr>'

    archivo = ''
    for destino, tema, titulo in [('planteos','Bloques','Preguntas y reclamos por bloque'), ('rondas','Presupuesto','Rondas ministeriales'), ('agenda','Agenda Legislativa','Cronología legislativa'), ('linea-f','Línea F','Licitación, cronograma y recorrido')]:
        archivo += fila_archivo(tema, f'<a href="#{destino}" data-panel="{destino}">{titulo}</a>')
    linea_f = [r for r in d['declaraciones'] if r['titulo'].startswith('Línea F')]
    body += panel('linea-f','Línea F · antecedentes',group(linea_f))
    usados = {'lineaf'}
    entradas_archivo = []
    for categoria in ['controversias','preguntas','temas','declaraciones','seguimiento','novedades']:
        for row in d[categoria]:
            for key in row['fuentes']:
                if key not in usados:
                    fuente = sources[key]
                    entradas_archivo.append((fecha_orden(row), fila_archivo(row['titulo'], f'<a href="{e(fuente["url"], quote=True)}">{e(fuente["etiqueta"])}</a>')))
                    usados.add(key)
    archivo += ''.join(fila for _, fila in sorted(entradas_archivo, key=lambda entrada: entrada[0], reverse=True))
    body += '<section id="archivo" aria-labelledby="archivo-titulo"><details><summary><h2 id="archivo-titulo" style="display:inline">Antecedentes y fuentes</h2></summary><div class="table-wrap"><table aria-labelledby="archivo-titulo"><thead><tr><th scope="col">Tema</th><th scope="col">Fuente o consulta</th></tr></thead><tbody>'+archivo+'</tbody></table></div><a class="back-top" href="#inicio">↑ Volver arriba</a></details></section>'
    agenda=''
    futuros = sorted([r for r in d['agenda'] if r['fecha']>d['corte']],key=lambda r:r['fecha'])
    pasados = sorted([r for r in d['agenda'] if r['fecha']<=d['corte']],key=lambda r:r['fecha'],reverse=True)
    for row in futuros+pasados:
        if futuros and row==futuros[0]: agenda+='<h3>Próximos hitos</h3>'
        if row==pasados[0]: agenda+='<h3>Actividades realizadas</h3>'
        day = '/'.join(reversed(row['fecha'].split('-')))
        agenda+=f'<div class="ag-item"><span class="ag-fecha">{day}</span><div class="ag-body"><strong>{e(row["titulo"])}</strong><span>{e(row["texto"])}</span><small class="sources">{refs(row)}</small></div></div>'
    banks = ' · '.join(f'<span title="{e(block["titulo"], quote=True)}">{e(block["filtro"])} <strong>{block["bancas"]}</strong></span>' for block in d['bloques'])
    body += f'<aside id="votos" class="banks-strip" tabindex="0" aria-label="Bancas por bloque. Desplazamiento horizontal en pantallas pequeñas."><p><strong>Bancas</strong> · {banks} · <strong>Total: 60</strong> · {refs(d["bloques"][0])} · <a class="back-top" href="#inicio">↑ Volver arriba</a></p></aside>'
    body += f'<footer>Monitor Legislativo Porteño · CABA · {date} ART · Fuentes oficiales, actores y prensa identificadas en cada registro.</footer>'
    body += panel('agenda','Agenda Legislativa',agenda)
    body += panel('rondas','Rondas ministeriales y reuniones informativas',group(d['rondas']))
    return body
