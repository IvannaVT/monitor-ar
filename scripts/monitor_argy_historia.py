"""E4 — historial y tendencias de Monitor Argy. Candidato no publicable."""
import datetime as dt
import html
import json
import math
from decimal import Decimal
from pathlib import Path
from urllib.request import Request,urlopen
from extract_monitor_argy import SERIES,RATES,URL,require,read_json,digest,encode,write_atomic

VISIBLE=[s for s in SERIES if SERIES[s][2]!="control_ipc"]
MONTHS=["ene","feb","mar","abr","may","jun","jul","ago","sep","oct","nov","dic"]

def period_label(sid, date):
    d=dt.date.fromisoformat(date)
    f=SERIES[sid][1]
    if sid=="pobreza_nowcast":
        end=d.month+5
        return f"{MONTHS[d.month-1]} {d.year} – {MONTHS[(end-1)%12]} {d.year+(end-1)//12}"
    if f=="S":
        return f"{1 if d.month==1 else 2}.º semestre {d.year}"
    if f=="Q":
        return f"{(d.month-1)//3+1}.º trimestre {d.year}"
    if f=="M":
        return f"{MONTHS[d.month-1]} {d.year}"
    return d.strftime("%d/%m/%Y")

def contiguous(sid,a,b):
    a,b=dt.date.fromisoformat(a),dt.date.fromisoformat(b)
    f=SERIES[sid][1]
    if f=="D":
        # Última observación disponible, sin suponer calendario hábil.
        return 0<(b-a).days<=7
    months=(b.year-a.year)*12+b.month-a.month
    return months==({"M":1,"Q":3,"S":6}[f] if sid!="pobreza_nowcast" else 1)

def parse_history(raw, row):
    d=read_json(raw)
    sid=row["id"]
    for field,expected in {
        "id":sid,"unidad":row["unidad"],"frecuencia":row["frecuencia"],
        "descripcion":row["descripcion_original"],
        "desestacionalizacion":row["desestacionalizacion"],
        "ultimaFecha":row["periodo_inicio_o_fecha"],"ultimoValor":row["valor"]
    }.items():
        require(d.get(field)==expected,sid+": catálogo/detalle discrepan: "+field)
    # El detalle añade archivos de origen al objeto fuente; exigir coincidencia de los campos del catálogo y preservar detalle original por huella.
    source=d.get("fuente",{})
    require(all(source.get(k)==v for k,v in row["fuente_original_declarada"].items()),sid+": fuente declarada discrepante")
    require(d.get("frescura")=="vigente",sid+": detalle no vigente")
    points=[]
    for p in d["puntos"]:
        day=dt.date.fromisoformat(p["fecha"])
        v=p["valor"]
        require(day<=dt.date.fromisoformat(row["periodo_inicio_o_fecha"]),"Punto futuro")
        require(type(v) in (int,float) and math.isfinite(v),"Valor inválido")
        require(sid not in RATES or 0<=v<=100,"Tasa inválida")
        f=row["frecuencia"]
        require(f=="D" or day.day==1,"Período irregular")
        require(f!="Q" or day.month in (1,4,7,10),"Trimestre irregular")
        require(sid not in {"pobreza_personas","indigencia_personas"} or day.month in (1,7),"Semestre irregular")
        points.append({"fecha":day.isoformat(),"valor":v})
    points.sort(key=lambda p:p["fecha"])
    require(len({p["fecha"] for p in points})==len(points),"Fechas duplicadas")
    require(points and points[-1]=={"fecha":row["periodo_inicio_o_fecha"],"valor":row["valor"]},"Último punto inconsistente")
    return points

def trend(sid,points):
    if len(points)<2 or not contiguous(sid,points[-2]["fecha"],points[-1]["fecha"]):
        return {"flecha":"—","color":"neutro","delta_pp":None,"comparacion":None}
    a,b=points[-2:]
    delta=Decimal(str(b["valor"]))-Decimal(str(a["valor"]))
    arrow="↑" if delta>0 else "↓" if delta<0 else "→"
    direction=0 if not delta else 1 if delta>0 else -1
    preference=1 if sid.startswith(("emae_","pbi_")) else -1 if sid in {"pobreza_personas","indigencia_personas","pobreza_nowcast","mora_familias"} else 0
    color="favorable" if direction*preference>0 else "desfavorable" if direction*preference<0 else "neutro"
    return {"flecha":arrow,"color":color,"delta_pp":str(delta),"comparacion":a["fecha"]}

def spark(sid,points):
    pts=points[-12:]
    if len(pts)<3:
        return ""
    lo=min(p["valor"] for p in pts); hi=max(p["valor"] for p in pts)
    width=140
    coords=[(4+i*132/(len(pts)-1),24 if hi==lo else 42-36*(p["valor"]-lo)/(hi-lo)) for i,p in enumerate(pts)]
    lines=[]
    for i in range(1,len(pts)):
        if contiguous(sid,pts[i-1]["fecha"],pts[i]["fecha"]):
            x,y=coords[i-1]; X,Y=coords[i]
            lines.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{X:.1f}" y2="{Y:.1f}"/>')
    dots="".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.5" fill="currentColor" stroke="none"/>' for x,y in coords)
    return f'<svg viewBox="0 0 {width} 48" role="img" aria-label="Últimas {len(pts)} observaciones; huecos sin unir" stroke="currentColor" stroke-width="1.6" fill="none">{"".join(lines)}{dots}</svg>'

def render(report):
    esc=lambda s:html.escape(str(s),quote=True)
    cards={}
    for sid,x in report["series"].items():
        row=x["observacion"]; t=x["tendencia"]; points=x["puntos"]
        value=format(row["valor"],f'.{row["decimales"]}f').replace(".",",")
        delta=t["delta_pp"]
        if delta is None:
            comparison="Sin período anterior comparable"
        else:
            d=Decimal(delta)
            rounded=f"{d:+.1f}".replace(".",",")
            delta_text=("+" if d>0 else "−")+"<0,1" if d and abs(d)<Decimal("0.05") else rounded
            comparison=f'{delta_text} p.p. frente a {period_label(sid,t["comparacion"])}'
        src=row["fuente_original_declarada"]
        label={
            "emae_interanual":"EMAE · variación interanual",
            "emae_desest_mensual":"EMAE · variación mensual desest.",
            "pbi_interanual":"PBI · variación interanual",
            "pbi_desest_trimestral":"PBI · variación trimestral desest.",
            "pobreza_personas":"Pobreza (personas)",
            "indigencia_personas":"Indigencia (personas)",
            "pobreza_nowcast":"Pobreza estimada · semestre móvil",
            "credito_familias_real_interanual":"Crédito real a familias · i.a.",
            "credito_empresas_real_interanual":"Crédito real a empresas · i.a.",
            "mora_familias":"Morosidad de familias",
            "tasa_personales":"Préstamos personales · TNA",
        }[sid]
        cards[sid]=f'<article class="card"><h3>{esc(label)}</h3><div class="value">{esc(value)}%</div><p class="{t["color"]} trend">{t["flecha"]} {esc(comparison)}</p><p class="period">{esc(period_label(sid,row["periodo_inicio_o_fecha"]))}</p>{spark(sid,points)}<details><summary>Fuente y metodología</summary><p>{esc(row["descripcion_original"])}</p><p>Fuente declarada: <a href="{esc(src["web"])}" target="_blank" rel="noopener">{esc(src["nombre"])}</a> · vía <a href="{esc(row["endpoint_detalle"])}" target="_blank" rel="noopener">Monitor Argy</a>.</p><p>Publicación original: pendiente de cotejo. Datos candidatos.</p><p>Historia recuperada: {len(points)} observaciones. La flecha compara la variación o tasa con su período anterior, en p.p.; no el nivel de la variable. Sin completar faltantes.</p></details></article>'
    groups=[("Actividad económica","actividad"),("Condiciones de vida","condiciones_de_vida"),("Crédito y endeudamiento","credito")]
    body="".join('<section><h2>'+title+'</h2>'+('<p class="period">BCRA · variaciones reales calculadas</p>' if group=="credito" else "")+'<div class="grid">'+"".join(cards[s] for s in VISIBLE if SERIES[s][2]==group)+'</div></section>' for title,group in groups)
    return '<!doctype html><html lang="es-AR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Monitor AR · Economía y confianza</title><style>body{margin:0;background:#0c1e35;color:#e8f0fa;font:15px/1.5 system-ui,sans-serif}header{background:#152a47;border-bottom:1px solid #294567;padding:14px 24px;font:600 16px monospace}main{max-width:920px;margin:auto;padding:22px}h1{font-size:26px;margin:0}h2{font-size:17px;margin:24px 0 10px}h3{font-size:11px;text-transform:uppercase;letter-spacing:.5px;color:#aac4de;min-height:32px;margin:0 0 6px}p{margin:5px 0}.notice{border:1px solid #826b45;padding:12px;border-radius:8px;background:#172c46}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px}.card{background:#152a47;border:1px solid #294567;border-radius:8px;padding:14px}.value{font:500 28px monospace}.period,.muted,details{font-size:12px;color:#abc6df}.trend{font-size:12px;font-weight:600;min-height:32px}.favorable{color:#22c07a}.desfavorable{color:#f06070}.neutro{color:#a9c4dd}svg{display:block;width:100%;max-width:160px;color:#80b9ff;margin:4px 0}details{border-top:1px solid #294567;padding-top:8px;margin-top:8px}summary{cursor:pointer;color:#a5c9f6;text-decoration:underline;text-underline-offset:2px;width:fit-content}summary:focus-visible{outline:2px solid #80b9ff;outline-offset:4px}a{color:#a5c9f6}footer{font-size:12px;color:#abc6df;margin-top:24px}</style><header>MONITOR AR · VISTA CANDIDATA</header><main><h1>Economía y confianza</h1><p class="notice">Vista de prueba · no publicable</p><details class="general"><summary>Fuentes y criterios metodológicos</summary><p>Valores y series de <a href="https://monitorargy.com/datos" target="_blank" rel="noopener">Monitor Argy</a>; cotejo con fuentes primarias pendiente. Las flechas comparan tasas o variaciones expresadas en puntos porcentuales, no niveles. Crédito real y tasa de préstamos: color neutro. La morosidad tiene interpretación inversa. Se muestran hasta 12 observaciones sin interpolación. La fecha es período estadístico, no publicación.</p><p>IPC oficial y confianza UTDT permanecen en el producto vigente. Fundar y Data CP no se incorporan a esta muestra.</p></details>'+body+'</main></html>'

def main():
    directory=Path("artifacts/monitor-argy")
    state=read_json((directory/"estado.json").read_bytes())
    report={"estado":"candidato_no_publicable","series":{}}
    for sid in VISIBLE:
        entry=state["latest"][sid]
        row=entry["observacion"]
        day=dt.date.fromisoformat(row["periodo_inicio_o_fecha"])
        start=f"{day.year-2}-01-01"
        url=URL+"/"+sid+"?desde="+start
        try:
            with urlopen(Request(url,headers={"Accept":"application/json","User-Agent":"MonitorAR-history/0.1"}),timeout=35) as r:
                raw=r.read(5_000_001)
            require(len(raw)<=5_000_000,"Límite excedido")
            points=parse_history(raw,row)
            sha=digest(raw)
            write_atomic(directory/"historia_original"/(sha+".json"),raw)
            x={"observacion":row,"puntos":points,"tendencia":trend(sid,points),"evidencia":{"url":url,"sha256":sha,"consulta_utc":dt.datetime.now(dt.timezone.utc).isoformat()}}
        except Exception as e:
            # Nunca se inventan puntos si falla el histórico.
            x={"observacion":row,"puntos":[],"tendencia":trend(sid,[]),"error_historia":str(e)}
        report["series"][sid]=x
        print(json.dumps({"id":sid,"nombre":row["nombre"],"valor":row["valor"],"periodo":row["periodo_inicio_o_fecha"],"decimales":row["decimales"],"tendencia":x["tendencia"],"n":len(x["puntos"]),"ultimos":x["puntos"][-12:],"error":x.get("error_historia")},ensure_ascii=False),flush=True)
    write_atomic(directory/"tendencias.json",encode(report))
    write_atomic(directory/"vista-candidata.html",render(report).encode())
    failed=sum("error_historia" in x for x in report["series"].values())
    print("Historias recuperadas:",len(VISIBLE)-failed,"de",len(VISIBLE))
    if failed:
        raise SystemExit("Historial incompleto; candidato no publicable")
if __name__=="__main__":
    main()
