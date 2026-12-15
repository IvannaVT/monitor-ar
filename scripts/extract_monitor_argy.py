"""Monitor AR: extractor de catálogo y registro incremental de últimas observaciones.
Salida candidata, no publicable. No modifica los extractores oficiales de IPC."""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

URL = "https://monitorargy.com/api/v1/series"
LIMIT = 15_000_000
# Unidad, frecuencia, uso, organismo esperado.
SERIES = {
    "emae_interanual": ("pct","M","actividad","INDEC"),
    "emae_desest_mensual": ("pct","M","actividad","INDEC"),
    "pbi_interanual": ("pct","Q","actividad","INDEC"),
    "pbi_desest_trimestral": ("pct","Q","actividad","INDEC"),
    "pobreza_personas": ("tasa","S","condiciones_de_vida","INDEC"),
    "indigencia_personas": ("tasa","S","condiciones_de_vida","INDEC"),
    "pobreza_nowcast": ("tasa","S","condiciones_de_vida","Universidad Torcuato Di Tella"),
    "credito_familias_real_interanual": ("pct","M","credito","BCRA"),
    "credito_empresas_real_interanual": ("pct","M","credito","BCRA"),
    "mora_familias": ("tasa","M","credito","BCRA"),
    "tasa_personales": ("tasa","D","credito","BCRA"),
    "ipc_mensual": ("pct","M","control_ipc","INDEC"),
    "ipc_interanual": ("pct","M","control_ipc","INDEC"),
}
RATES = {"pobreza_personas","indigencia_personas","pobreza_nowcast","mora_familias"}

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def strict_pairs(pairs):
    result = {}
    for k,v in pairs:
        require(k not in result, "Clave JSON duplicada: " + k)
        result[k] = v
    return result

def read_json(raw):
    return json.loads(raw, object_pairs_hook=strict_pairs)

def timestamp(value):
    ts = dt.datetime.fromisoformat(value)
    require(ts.tzinfo is not None, "Fecha sin zona horaria")
    return ts

def normalize(raw, consulted):
    require(len(raw) <= LIMIT, "Catálogo excede límite")
    data = read_json(raw)
    generated = timestamp(data["generado"])
    require(generated <= timestamp(consulted) + dt.timedelta(minutes=5), "Generación futura")
    entries = data["series"]
    by_id = {r["id"]:r for r in entries}
    require(len(by_id)==len(entries), "IDs duplicados")
    result = {}
    for sid,(unit,freq,group,producer) in SERIES.items():
        x = by_id[sid]
        require((x["unidad"],x["frecuencia"])==(unit,freq), sid+": cambio unidad/frecuencia")
        require(x["frescura"]=="vigente", sid+": dato no vigente")
        value = x["ultimoValor"]
        require(type(value) in (int,float) and math.isfinite(value), sid+": valor inválido")
        require(sid not in RATES or 0<=value<=100, sid+": tasa fuera de rango")
        day = dt.date.fromisoformat(x["ultimaFecha"])
        require(day<=generated.date(), sid+": período futuro")
        require(freq not in ("M","Q","S") or day.day==1, sid+": inicio irregular")
        require(freq!="Q" or day.month in (1,4,7,10), sid+": trimestre irregular")
        require(sid not in {"pobreza_personas","indigencia_personas"} or day.month in (1,7), sid+": semestre irregular")
        src = x["fuente"]
        require(src["nombre"]==producer or src["nombre"].startswith(producer+" —"), sid+": productor inesperado")
        require(src["web"].startswith("https://"), sid+": fuente inválida")
        require(type(x["decimales"]) is int and 0<=x["decimales"]<=6, sid+": precisión inválida")
        require(isinstance(x["descripcion"],str) and bool(x["descripcion"].strip()), sid+": descripción ausente")
        result[sid] = {
            "id":sid,"grupo":group,"nombre":x["nombre"],"descripcion_original":x["descripcion"],
            "valor":value,"unidad":unit,"frecuencia":freq,"decimales":x["decimales"],
            "periodo_inicio_o_fecha":day.isoformat(),
            "fecha_publicacion_original":None,"fuente_original_declarada":src,
            "proveedor":"Monitor Argy","endpoint_detalle":URL+"/"+sid,
            "desestacionalizacion":x["desestacionalizacion"],
            "tipo":"estimacion" if sid=="pobreza_nowcast" else ("calculo_via_proveedor" if sid.startswith("credito_") else "serie_reportada"),
            "verificacion_fuente_primaria":"pendiente","publicable":False,
        }
    return result, {"consulta_utc":consulted,"generado_proveedor":data["generado"],"sha256":digest(raw),"url":URL}

def empty():
    return {"schema_version":1,"estado":"candidato_no_publicable","latest":{},"eventos":[]}

def advance(previous, current, provenance):
    require(previous["schema_version"]==1 and previous["estado"]=="candidato_no_publicable","Estado incompatible")
    old = previous["latest"]
    require(not old or set(old)==set(SERIES),"Estado previo incompleto")
    require(set(current)==set(SERIES),"Lote incompleto")
    latest, events = dict(old), list(previous["eventos"])
    for sid, row in current.items():
        before = old.get(sid)
        if before:
            b = before["observacion"]
            require(row["periodo_inicio_o_fecha"]>=b["periodo_inicio_o_fecha"], sid+": retroceso temporal")
            # Cualquier cambio de definición se eleva; no se fusionan series incompatibles.
            for field in ("unidad","frecuencia","descripcion_original","desestacionalizacion","fuente_original_declarada","tipo"):
                require(row[field]==b[field], sid+": revisión metodológica "+field)
            if row==b:
                continue
            kind = "nuevo_periodo" if row["periodo_inicio_o_fecha"]!=b["periodo_inicio_o_fecha"] else "revision"
        else:
            kind = "alta_inicial"
        entry = {"observacion":row,"evidencia":provenance}
        events.append({"id":sid,"tipo":kind,"anterior":before,"nuevo":entry})
        latest[sid] = entry
    return {"schema_version":1,"estado":"candidato_no_publicable","latest":latest,"eventos":events}

def encode(value):
    return (json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def write_atomic(path, raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(raw)
        os.replace(name,path)
    finally:
        if os.path.exists(name):
            os.unlink(name)

def ingest(raw, directory, consulted):
    current, proof = normalize(raw,consulted)
    state_path = directory/"estado.json"
    previous = read_json(state_path.read_bytes()) if state_path.exists() else empty()
    candidate = advance(previous,current,proof)
    # La lectura fallida no modifica el último estado. La evidencia se escribe antes del estado.
    if candidate != previous:
        original = directory/"originales"/(proof["sha256"]+".json")
        if not original.exists():
            write_atomic(original,raw)
        else:
            require(digest(original.read_bytes())==proof["sha256"],"Original existente dañado")
        write_atomic(state_path,encode(candidate))
    return len(candidate["eventos"])-len(previous["eventos"])

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalogo",type=Path)
    p.add_argument("--directorio",type=Path,required=True)
    args = p.parse_args()
    if args.catalogo:
        raw = args.catalogo.read_bytes()
    else:
        with urlopen(Request(URL,headers={"Accept":"application/json","User-Agent":"MonitorAR-extract/1.0"}),timeout=45) as r:
            raw = r.read(LIMIT+1)
    consulted = dt.datetime.now(dt.timezone.utc).isoformat()
    changes = ingest(raw,args.directorio,consulted)
    print("Series controladas:",len(SERIES),"Eventos nuevos:",changes,"Estado: candidato no publicable")

if __name__=="__main__":
    main()
