"""E6: restaurar y actualizar una copia candidata sin alterar el lote de entrada."""
import argparse
import datetime as dt
import json
import shutil
import tempfile
from pathlib import Path
from urllib.request import Request,urlopen
from extract_monitor_argy import SERIES,URL,LIMIT,read_json,digest,require,ingest,encode,write_atomic
from monitor_argy_historia import VISIBLE,parse_history,trend,render

def get(url, limit):
    with urlopen(Request(url,headers={"Accept":"application/json","User-Agent":"MonitorAR-refresh/1.0"}),timeout=45) as response:
        raw=response.read(limit+1)
    require(len(raw)<=limit,"Límite excedido")
    return raw

def verify(directory):
    state=read_json((directory/"estado.json").read_bytes())
    report=read_json((directory/"tendencias.json").read_bytes())
    require(state["estado"]==report["estado"]=="candidato_no_publicable","Estado no admitido")
    require(set(state["latest"])==set(SERIES) and set(report["series"])==set(VISIBLE),"Lote incompleto")
    for entry in list(state["latest"].values())+[e[k] for e in state["eventos"] for k in ("anterior","nuevo") if e[k] is not None]:
        sha=entry["evidencia"]["sha256"]
        require(digest((directory/"originales"/(sha+".json")).read_bytes())==sha,"Catálogo dañado")
    for sid,x in report["series"].items():
        require(x["observacion"]==state["latest"][sid]["observacion"],sid+": estado discrepante")
        sha=x["evidencia"]["sha256"]
        raw=(directory/"historia_original"/(sha+".json")).read_bytes()
        require(digest(raw)==sha,sid+": original dañado")
        points=parse_history(raw,x["observacion"])
        require(points==x["puntos"] and trend(sid,points)==x["tendencia"],sid+": historial no reproducible")
    return state,report

def refresh(previous,output,full_history=False,fetch=get):
    require(previous.resolve()!=output.resolve() and not output.exists(),"Salida debe ser nueva")
    require(previous.resolve() not in output.resolve().parents,"Salida dentro del origen")
    old,report=verify(previous)
    now=dt.datetime.now(dt.timezone.utc).isoformat()
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        stage=Path(tmp)/"lote"
        shutil.copytree(previous,stage)
        added=ingest(fetch(URL,LIMIT),stage,now)
        state=read_json((stage/"estado.json").read_bytes())
        queries=0
        revisions=[]
        for sid in VISIBLE:
            before=report["series"][sid]
            row=state["latest"][sid]["observacion"]
            if not full_history and row==before["observacion"]:
                continue
            start=f'{dt.date.fromisoformat(row["periodo_inicio_o_fecha"]).year-2}-01-01'
            url=URL+"/"+sid+"?desde="+start
            raw=fetch(url,5_000_000)
            queries+=1
            points=parse_history(raw,row)
            old_points={p["fecha"]:p["valor"] for p in before["puntos"]}
            new_points={p["fecha"]:p["valor"] for p in points}
            require(all(d in new_points for d in old_points if d>=start),sid+": pérdida de puntos dentro de ventana")
            changes=[{"fecha":d,"anterior":old_points[d],"nuevo":v} for d,v in new_points.items() if d in old_points and old_points[d]!=v]
            sha=digest(raw)
            write_atomic(stage/"historia_original"/(sha+".json"),raw)
            if changes:
                revisions.append({"id":sid,"sha_anterior":before["evidencia"]["sha256"],"sha_nuevo":sha,"cambios":changes})
            report["series"][sid]={"observacion":row,"puntos":points,"tendencia":trend(sid,points),"evidencia":{"url":url,"sha256":sha,"consulta_utc":now}}
        write_atomic(stage/"tendencias.json",encode(report))
        write_atomic(stage/"vista-candidata.html",render(report).encode())
        # Las revisiones de historia se acumulan separadamente de altas/revisiones del último período.
        ledger=stage/"revisiones_historia.json"
        history=read_json(ledger.read_bytes()) if ledger.exists() else []
        if revisions:
            history.append({"consulta_utc":now,"revisiones":revisions})
        write_atomic(ledger,encode(history))
        verify(stage)
        summary={"estado":"candidato_no_publicable","consulta_utc":now,"eventos_catalogo":added,"consultas_detalle":queries,"series_con_revisiones_historicas":len(revisions),"modo":"historia_completa" if full_history else "incremental"}
        write_atomic(stage/"control_actualizacion.json",encode(summary))
        stage.rename(output)
    return summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--previo",type=Path,required=True)
    p.add_argument("--salida",type=Path,required=True)
    p.add_argument("--historia-completa",action="store_true")
    a=p.parse_args()
    print(json.dumps(refresh(a.previo,a.salida,a.historia_completa),ensure_ascii=False))
if __name__=="__main__":
    main()
