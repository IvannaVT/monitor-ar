"""Compactar cabecera L2 en copia de revisión, sin consultar datos."""
import argparse
import html
import re
from pathlib import Path

SHORT = {"Fuerza por Buenos Aires":"FxBA", "La Libertad avanza":"LLA", "Vamos por más":"VPM", "Confianza y Desarrollo":"CD", "Ciudadanos Unidos / UCR":"CU / UCR", "Frente de Izquierda de los Trabajadores / PO":"FIT / PO", "Transformación":"TRA"}
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;500;600&amp;family=IBM+Plex+Mono:wght@400;500&amp;display=swap" rel="stylesheet">\n'
CSS = '''<style id="leg-ux-compact">
:root[data-theme="light"]{--bg:#FFFFFF;--surface:#FFFFFF;--border:#D5DEEA;--text:#14253D;--muted:#455D78;--accent:#205DB5}
body{font-family:'IBM Plex Sans',system-ui,sans-serif}
#leg-institucional .leginst-k strong{font-family:'IBM Plex Mono',monospace;font-weight:500;color:var(--text)}
#leg-institucional .leginst-k span{font-size:12px}
#leg-institucional .leginst-grid{grid-template-columns:repeat(auto-fit,minmax(min(140px,100%),1fr))}
#leg-institucional .leginst-bstrip{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:5px;margin:4px 0 12px}
#leg-institucional .leginst-bchip{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;min-width:0;border:1px solid var(--border);border-radius:8px;padding:5px 3px;background:var(--surface);color:var(--muted);font-size:11px;line-height:1.3;text-align:center}
#leg-institucional .leginst-bchip strong{font:500 13px/1.35 'IBM Plex Mono',monospace;color:var(--text);white-space:nowrap}
#leg-institucional .leginst-bchip.incomplete strong{color:var(--yellow)}
#leg-institucional .leginst-bchip.incomplete{border-color:var(--yellow)}
#leg-institucional .leginst-attlabel{font:500 11px/1.4 'IBM Plex Mono',monospace;letter-spacing:.3px;text-transform:uppercase;color:var(--muted);margin:8px 0 3px}
@media(max-width:640px){#leg-institucional .leginst-bstrip{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media(max-width:340px){#leg-institucional .leginst-bstrip{grid-template-columns:repeat(3,minmax(0,1fr))}}
</style>'''

def compact(page):
    if 'id="leg-ux-compact"' in page: raise ValueError('Ajuste ya aplicado')
    start='<h3>Asistencia por bloque</h3>'
    end='<h3>Actividad de la sesión</h3>'
    if page.count(start)!=1 or page.count(end)!=1: raise ValueError('Anclajes L2 no únicos')
    a=page.index(start); b=page.index(end,a)
    raw=page[a+len(start):b]
    rows=re.findall(r'<div class="leginst-b"><strong>(.*?)</strong><span>(\d+)/(\d+)</span><progress value="(\d+)" max="(\d+)"></progress></div>',raw)
    if not rows or len(rows)!=raw.count('class="leginst-b"'): raise ValueError('Bloques incompletos')
    chips=[]
    for name,p,n,p2,n2 in rows:
        if (p,n)!=(p2,n2) or not 0<=int(p)<=int(n): raise ValueError('Asistencia incongruente')
        label=html.escape(SHORT.get(html.unescape(name),html.unescape(name)),quote=True)
        full=html.escape(html.unescape(name),quote=True)
        extra=' incomplete' if p!=n else ''
        chips.append(f'<div class="leginst-bchip{extra}" role="listitem" title="{full}" aria-label="{full}: {p} presentes de {n}"><span>{label}</span><strong>{p}/{n}</strong></div>')
    strip='<h3 class="leginst-attlabel">Asistencia por bloque</h3><div class="leginst-bstrip" role="list" aria-label="Asistencia por bloque">'+''.join(chips)+'</div>'
    updated=page[:a]+strip+page[b:]
    if updated.count('</head>')!=1: raise ValueError('Cabecera no única')
    updated=updated.replace('</head>',FONTS+CSS+'\n</head>',1)
    assert updated.replace(FONTS+CSS+'\n','',1).replace(strip,page[a:b],1)==page
    return updated

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('origen',type=Path);p.add_argument('salida',type=Path)
    a=p.parse_args(); a.salida.write_text(compact(a.origen.read_text(encoding='utf-8')),encoding='utf-8')
