"""Integra E4 en una copia de _site, exclusivamente para revisión.
No altera index.html versionado, ni habilita publicación."""
import argparse
import re
from pathlib import Path
from html.parser import HTMLParser
from extract_monitor_argy import read_json, require
from monitor_argy_historia import VISIBLE, render

ANCHOR='  <div class="chart-wrap">\n    <div class="chart-head">\n      <div><h3>Inflación mensual: país y Ciudad de Buenos Aires</h3>'
CSS="""
#economia-candidata{margin:22px 0 24px}
#economia-candidata .notice{font-size:12px;color:var(--fg-dim);border:1px solid var(--border);padding:8px 12px;border-radius:var(--r)}
#economia-candidata h2{font-size:16px;margin:20px 0 8px;color:var(--fg)}
#economia-candidata h3{font-size:10px;letter-spacing:.5px;text-transform:uppercase;color:var(--fg-dim);min-height:30px;margin:0 0 6px}
#economia-candidata .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(180px,100%),1fr));gap:10px}
#economia-candidata .card{min-width:0;background:var(--surface);border:1px solid var(--border);border-radius:var(--r);padding:14px}
#economia-candidata .value{font:500 26px 'IBM Plex Mono',monospace;color:var(--fg)}
#economia-candidata .trend{font-size:12px;font-weight:600;min-height:30px}
#economia-candidata .favorable{color:var(--pos)}
#economia-candidata .desfavorable{color:var(--neg)}
#economia-candidata .neutro,#economia-candidata .period{color:var(--fg-dim)}
#economia-candidata .period{font-size:12px}
#economia-candidata svg{display:block;width:100%;max-width:160px;color:var(--accent);margin:4px 0}
#economia-candidata details{font-size:12px;border-top:1px solid var(--border);padding-top:8px;margin-top:8px;overflow-wrap:anywhere;color:var(--fg-dim)}
#economia-candidata summary{cursor:pointer;color:var(--accent);text-decoration:underline;text-underline-offset:2px}
#economia-candidata summary:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
#economia-candidata a{color:var(--accent)}
"""
class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.details=0
        self.summary=0
        self.text=[]
    def handle_starttag(self,tag,attrs):
        if tag=="details": self.details+=1
        if tag=="summary": self.summary+=1
    def handle_endtag(self,tag):
        if tag=="details": self.details-=1
        if tag=="summary": self.summary-=1
    def handle_data(self,data):
        if not self.details or self.summary: self.text.append(data)

def integrate(index,report):
    require(report["estado"]=="candidato_no_publicable","Estado inesperado")
    require(set(report["series"])==set(VISIBLE),"Series incompletas")
    require(all(not x["observacion"]["publicable"] and "error_historia" not in x and x["puntos"] for x in report["series"].values()),"Candidato incompleto")
    full=render(report)
    require(full.count("<main>")==1 and full.count("</main>")==1,"Estructura E4 inesperada")
    fragment=full.split("<main>",1)[1].split("</main>",1)[0]
    fragment=fragment.replace("<h1>Economía y confianza</h1>","",1)
    # La identificación técnica de la muestra, procedencia y reservas queda en el desplegable.
    # Conservar únicamente el aviso breve de candidato fuera del enlace.
    disclosure=('<p><strong>Vista previa aislada.</strong> Datos del catálogo de <a href="https://monitorargy.com/datos" target="_blank" rel="noopener">Monitor Argy</a>. Período de referencia por indicador; no equivale a fecha de publicación. Verificación primaria pendiente. El IPC oficial de Nación y CABA y la confianza UTDT se conservan en sus paneles actuales, fuera de esta muestra.</p>')
    anchor="<summary>Fuentes y criterios metodológicos</summary>"
    require(fragment.count(anchor)==1,"Enlace metodológico general ausente")
    fragment=fragment.replace(anchor,anchor+disclosure,1)
    require(fragment.count('<article class="card">')==11,"Número de tarjetas incorrecto")
    parser=VisibleText()
    parser.feed(fragment)
    require("monitor argy" not in " ".join(parser.text).lower(),"Proveedor expuesto en pantalla")
    require("BCRA · variaciones reales calculadas" in fragment,"Subtítulo aprobado ausente")
    require(index.count(ANCHOR)==1,"No se identifica anclaje único")
    require('id="economia-candidata"' not in index,"Integración duplicada")
    block='<style>'+CSS+'</style><div id="economia-candidata" aria-label="Indicadores económicos candidatos">'+fragment+'</div>\n'
    candidate=index.replace(ANCHOR,block+ANCHOR,1)
    require(candidate.replace(block,"",1)==index,"Cambio fuera del módulo")
    return candidate

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--site",type=Path,required=True)
    p.add_argument("--report",type=Path,required=True)
    args=p.parse_args()
    path=args.site/"index.html"
    index=path.read_text(encoding="utf-8")
    candidate=integrate(index,read_json(args.report.read_bytes()))
    path.write_text(candidate,encoding="utf-8")
    print("Vista integrada: 11 tarjetas, fuentes desplegables; resto de index intacto. Solo revisión.")
if __name__=="__main__":
    main()
