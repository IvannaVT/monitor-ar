"""Monitor LEG — registros oficiales por sesión. Solo candidato; no modifica presupuesto ni producción."""
import argparse
import collections
import datetime as dt
import hashlib
import html
import json
import re
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request,urlopen
from bs4 import BeautifulSoup

BASE="https://www.legislatura.gob.ar/InfoSesion/"
MONTHS="enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def txt(el):
    require(el is not None,"Elemento oficial ausente")
    return el.get_text(" ",strip=True)

def fetch(url):
    p=urlparse(url)
    require(p.scheme=="https" and p.hostname in ("www.legislatura.gob.ar","parlamentaria.legislatura.gob.ar"),"Fuente no admitida")
    with urlopen(Request(url,headers={"User-Agent":"MonitorLEG/0.1","Accept":"text/html"}),timeout=35) as r:
        raw=r.read(5_000_001)
    require(len(raw)<=5_000_000,"Respuesta demasiado grande")
    return raw

def table(soup,id,headers):
    t=soup.select_one("#"+id)
    require(t is not None,"Tabla ausente: "+id)
    require([txt(x) for x in t.select("thead th")]==headers,"Encabezados cambiaron: "+id)
    rows=[r.find_all("td",recursive=False) for r in t.select("tbody tr")]
    require(all(len(r)==len(headers) for r in rows),"Fila irregular: "+id)
    return rows

def classify(desc):
    if re.match(r"Ley nro\. \d+",desc): return "ley_numerada"
    if desc.startswith("Ley con sanción inicial"): return "ley_sancion_inicial"
    if re.match(r"Resolución nro\. \d+",desc): return "resolucion"
    if re.match(r"Declaración nro\. \d+",desc): return "declaracion"
    return "otro"

def parse_session(raw,expected_id=None):
    s=BeautifulSoup(raw,"html.parser")
    selected=s.select_one("#sesSelect option[selected]")
    sid=selected["value"]
    require(sid.isdigit() and (expected_id is None or sid==str(expected_id)),"Identidad de sesión discrepante")
    title=txt(s.select_one("h1"))
    heading=s.select_one("h1").parent
    d=re.search(r"(\d{1,2}) de ([a-z]+) de (\d{4})",txt(heading),re.I)
    order=re.search(r"Orden (\d+-\d{4})",txt(heading))
    require(d and order,"Fecha u orden ausente")
    date=dt.date(int(d[3]),MONTHS.index(d[2].lower())+1,int(d[1]))
    require(date<=dt.date.today() and selected.get_text(strip=True).startswith(date.strftime("%d/%m/%Y")),"Fecha de sesión discrepante")
    attend=[]
    for cells in table(s,"tablaPresentes",["Legislador/a","Bloque","Estado"]):
        name,block,status=map(txt,cells)
        a=cells[0].find("a",href=True)
        profile=a["href"] if a else None
        require(name and block and status in ("Presente","Ausente con aviso","Ausente sin aviso"),"Estado de asistencia desconocido")
        attend.append({"legislador":name,"bloque":block,"estado":status,"perfil":profile})
    require(len({x["legislador"] for x in attend})==len(attend),"Legislador duplicado")
    kpis=[txt(x) for x in s.select(".ses-kpi")]
    present=re.search(r"(\d+) Presentes de (\d+)"," ".join(kpis))
    counts=collections.Counter(x["estado"] for x in attend)
    require(present and int(present[2])==len(attend)==60 and counts["Presente"]==int(present[1]),"Asistencia no concilia")
    for status in ("Ausente con aviso","Ausente sin aviso"):
        p=re.search(r"(\d+) "+status.replace("Ausente","Ausentes")," ".join(kpis))
        require(p and int(p[1])==counts[status],"Ausencia no concilia")
    sanctions=[]
    for cells in table(s,"tablaSanciones",["Tipo","Expediente","Descripción"]):
        kind,exp,desc=map(txt,cells)
        urls=[]
        for a in cells[1].find_all("a",href=True):
            p=urlparse(a["href"])
            require(p.scheme=="https" and p.hostname=="parlamentaria.legislatura.gob.ar","Enlace de expediente no admitido")
            urls.append({"expediente":txt(a),"url":a["href"]})
        require(kind and exp and desc,"Sanción incompleta")
        sanctions.append({"tipo_original":kind,"expediente_original":exp,"descripcion_original":desc,"categoria":classify(desc),"enlaces":urls})
    keys=[(x["tipo_original"],x["expediente_original"],x["descripcion_original"]) for x in sanctions]
    require(len(set(keys))==len(keys),"Fila de sanción duplicada")
    published=re.search(r"Todas \((\d+)\)",txt(s.select_one('#sanciones [data-filtro-tabla="tablaSanciones"]')))
    require(published and int(published[1])==len(sanctions),"Sanciones no concilian")
    votes=s.select_one("#votaciones")
    require(votes is not None,"Panel de votaciones ausente")
    no_votes="no se registraron votaciones nominales" in txt(votes).lower()
    vote_cards=votes.select(".ses-votacion")
    require(not(no_votes and vote_cards),"Votaciones contradictorias")
    nominal=[]
    for v in vote_cards:
        b=v.select_one("[data-votacion]")
        require(b and b["data-votacion"].isdigit(),"Identidad nominal ausente")
        nominal.append({"id_votacion":b["data-votacion"],"texto_publicado":txt(v)})
    require(len({v["id_votacion"] for v in nominal})==len(nominal),"Votación duplicada")
    require(no_votes or nominal,"Cobertura de votaciones indeterminada")
    blocks={}
    for x in attend:
        b=blocks.setdefault(x["bloque"],{"registrados":0,"presentes":0})
        b["registrados"]+=1
        b["presentes"]+=int(x["estado"]=="Presente")
    return {"id_sesion":sid,"fecha":date.isoformat(),"orden":order[1],"tipo":title,"asistencia":dict(counts),"total_registrados":len(attend),"bloques":blocks,"legisladores":attend,"sanciones":sanctions,"categorias":dict(collections.Counter(x["categoria"] for x in sanctions)),"votaciones_nominales":{"estado":"sin_nominales_registradas" if no_votes else "listado_recuperado_detalle_pendiente","cantidad":len(nominal),"registros":nominal},"fuente":{"url":BASE+sid,"sha256":sha(raw)}}

def parse_exp(raw,expected):
    s=BeautifulSoup(raw,"html.parser")
    prefix="#ContentPlaceHolder1_expedienteVistaOK_"
    office=txt(s.select_one(prefix+"lblUltMovOficina"))
    status=txt(s.select_one(prefix+"lblUltMov"))
    require(re.search(r"Expediente\s+"+re.escape(expected),txt(s),re.I),"Identidad de expediente discrepante")
    d=re.match(r"(\d{2}/\d{2}/\d{4})\s+(.+)",office)
    require(d and status,"Movimiento incompleto")
    return {"expediente":expected,"fecha_movimiento":dt.datetime.strptime(d[1],"%d/%m/%Y").date().isoformat(),"oficina":d[2],"estado_original":status,"sha256":sha(raw)}

def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")

def render(data,existing):
    e=lambda x:html.escape(str(x),quote=True)
    sessions=sorted(data["sesiones"],key=lambda x:(x["fecha"],x["id_sesion"]),reverse=True)
    s=sessions[0]
    blocks="".join(f'<div class="leginst-b"><strong>{e(b)}</strong><span>{v["presentes"]}/{v["registrados"]}</span><progress value="{v["presentes"]}" max="{v["registrados"]}"></progress></div>' for b,v in sorted(s["bloques"].items(),key=lambda x:-x[1]["registrados"]))
    labels={"ley_numerada":"Leyes numeradas","ley_sancion_inicial":"Sanción inicial","resolucion":"Resoluciones","declaracion":"Declaraciones","otro":"Otros registros"}
    cats="".join(f'<div class="leginst-k"><strong>{s["categorias"].get(k,0)}</strong><span>{e(v)}</span></div>' for k,v in labels.items() if k in s["categorias"])
    rows="".join(f'<li><strong>{e(x["expediente_original"])}</strong> · {e(x["descripcion_original"])} '+ " ".join(f'<a href="{e(a["url"])}" target="_blank" rel="noopener">{e(a["expediente"])}</a>' for a in x["enlaces"])+"</li>" for x in s["sanciones"])
    hist="".join(f'<li><strong>{e(x["fecha"])} · {e(x["tipo"])}</strong> · {x["asistencia"].get("Presente",0)}/{x["total_registrados"]} presentes · {len(x["sanciones"])} registros de sanción · {x["votaciones_nominales"]["cantidad"]} votaciones nominales listadas <a href="{e(x["fuente"]["url"])}" target="_blank" rel="noopener">Sesión</a></li>' for x in sessions)
    exp=data["expediente_prueba"]
    status="Sin votaciones nominales registradas" if s["votaciones_nominales"]["estado"]=="sin_nominales_registradas" else "Votaciones nominales listadas; detalle individual pendiente"
    block=f'''<style>#leg-institucional{{border:1px solid var(--border);border-radius:8px;padding:14px;margin:12px 0}}#leg-institucional .leginst-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:8px;margin:10px 0}}#leg-institucional .leginst-k{{padding:12px;border:1px solid var(--border);border-radius:6px;background:var(--surface)}}#leg-institucional .leginst-k strong{{display:block;font-size:1.5rem;color:var(--accent)}}#leg-institucional .leginst-k span{{font-size:.83rem;color:var(--muted)}}#leg-institucional .leginst-b{{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:3px 12px;margin:8px 0}}#leg-institucional progress{{grid-column:1/-1;width:100%;accent-color:var(--accent)}}#leg-institucional summary{{color:var(--link);text-decoration:underline;cursor:pointer;padding:8px 0}}#leg-institucional li{{margin:5px 0;overflow-wrap:anywhere}}</style><section id="leg-institucional"><h2>Actividad parlamentaria · CABA</h2><p class="section-note">Vista candidata · {e(s["fecha"])} · {e(s["tipo"])}</p><div class="leginst-grid"><div class="leginst-k"><strong>{s["asistencia"].get("Presente",0)}/{s["total_registrados"]}</strong><span>Presentes</span></div><div class="leginst-k"><strong>{len(s["bloques"])}</strong><span>Bloques registrados</span></div><div class="leginst-k"><strong>{len(s["sanciones"])}</strong><span>Registros de sanción</span></div><div class="leginst-k"><strong>{s["votaciones_nominales"]["cantidad"]}</strong><span>Votaciones nominales listadas</span></div></div><h3>Asistencia por bloque</h3>{blocks}<h3>Actividad de la sesión</h3><div class="leginst-grid">{cats}</div><p>{status}</p><details><summary>Consultar sanciones y expedientes ({len(s["sanciones"])})</summary><ul>{rows}</ul></details><details><summary>Sesiones recuperadas ({len(sessions)})</summary><ul>{hist}</ul></details><details><summary>Seguimiento de expediente · {e(exp["expediente"])}</summary><p>{e(exp["fecha_movimiento"])} · {e(exp["oficina"])} · {e(exp["estado_original"])}</p><a href="{e(exp["url"])}" target="_blank" rel="noopener">Ficha oficial</a></details><details><summary>Fuentes y metodología</summary><p>Datos de la <a href="{e(s["fuente"]["url"])}" target="_blank" rel="noopener">Legislatura porteña</a>. La composición representa el registro de asistencia de cada sesión, no un padrón vigente independiente. Se cuentan filas publicadas de sanciones, no expedientes únicos ni leyes promulgadas. Ley numerada y sanción inicial se mantienen separadas. La ausencia de nominales registradas no implica que no hubo votaciones. No se atribuyen votos individuales ni acuerdos entre bloques a partir de asistencia. El movimiento de un expediente no acredita promulgación. Candidato no publicado; cobertura histórica limitada a las sesiones recuperadas.</p></details></section>'''
    # Inserción independiente, sin modificar el HTML revisado del presupuesto.
    anchor='<div class="wrap">'
    require(existing.count(anchor)==1,"Anclaje no único")
    result=existing.replace(anchor,anchor+block,1)
    require(result.replace(block,"",1)==existing,"Cambios ajenos al módulo")
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--previo",type=Path,required=True)
    p.add_argument("--salida",type=Path,required=True)
    p.add_argument("--sitio",type=Path,required=True)
    a=p.parse_args()
    out=a.salida
    out.mkdir(parents=True,exist_ok=True)
    l1=(a.previo/"sesion.html").read_bytes()
    original=json.loads((a.previo/"informe.json").read_text())
    require(sha(l1)==original["sesion"]["sha256"],"L1 no concilia")
    first=parse_session(l1,"1357")
    # La ruta histórica se obtiene del selector y JavaScript públicos del L1, no se adivina.
    selector=BeautifulSoup(l1,"html.parser").select_one('#sesSelect option[value="1355"]')
    require(txt(selector).startswith("03/12/2026"),"Sesión anterior no acreditada")
    raw=fetch(BASE+"1355")
    second=parse_session(raw,"1355")
    expraw=(a.previo/"expediente.html").read_bytes()
    require(sha(expraw)==original["expediente"]["sha256"],"Expediente L1 no concilia")
    exp=parse_exp(expraw,"3084-J-2026")
    exp["url"]=original["expediente"]["url"]
    for blob in (l1,raw,expraw):
        (out/"originales").mkdir(exist_ok=True)
        (out/"originales"/(sha(blob)+".html")).write_bytes(blob)
    data={"schema_version":1,"estado":"candidato_no_publicable","consulta_historia_utc":dt.datetime.now(dt.timezone.utc).isoformat(),"sesiones":[first,second],"expediente_prueba":exp}
    save(out/"legislativo_institucional.json",data)
    page=a.sitio/"monitor_leg.html"
    page.write_text(render(data,page.read_text(encoding="utf-8")),encoding="utf-8")
    for s in data["sesiones"]:
        print(json.dumps({k:s[k] for k in ("id_sesion","fecha","orden","asistencia","bloques","categorias")}|{"nominales":s["votaciones_nominales"]["cantidad"],"sanciones":len(s["sanciones"])},ensure_ascii=False))
    print("Expediente:",json.dumps(exp,ensure_ascii=False))
    print("Vista institucional integrada en copia de revisión.")
if __name__=="__main__":
    main()
