"""Isolated V7 admission contract. Never writes production or masters."""
from collections import defaultdict, Counter
from decimal import Decimal, InvalidOperation
import re

ROLES = {"img_pos", "img_neg", "gest_aprob", "gest_desaprob"}
TEMPORAL = {142,143,1206,1337,1364,1573,2152,2154}
DUPLICATES = {2377:1950}
FIELDS = ("pregunta_id","universo_id","denominador_id","metodologia_id","instrumento_id")
PULSO = {2541,2542}

def valid_value(o):
    try:
        v = Decimal(str(o.get("resultado")).replace(",","."))
        return v.is_finite() and 0 <= v <= 100 and o.get("unidad") in ("%","porcentaje","porcentual")
    except (InvalidOperation, ValueError):
        return False

def valid_month(o):
    m,y = str(o.get("mes_nominal","")),str(o.get("anio",""))
    return bool(re.fullmatch(r"\d{1,2}",m) and 1 <= int(m) <= 12 and re.fullmatch(r"\d{4}",y))

def present(s):
    return isinstance(s,str) and bool(s.strip()) and s.strip().lower() not in {"no informado","no disponible","pendiente","sin dato","no consta"}

def evaluate(observations, duplicates=None):
    """Accept explicit evidence only; no inference from dates, row order or equal values."""
    dup = {**(duplicates or {}), **DUPLICATES}
    audit, groups, cells, orders = [],defaultdict(list),defaultdict(list),defaultdict(set)
    seen = set()
    for o in observations:
        f=o["fila"]
        if f in seen: raise ValueError("Repeated source locator")
        seen.add(f)
        if o.get("id_ola") and type(o.get("orden_ola")) is int and o["orden_ola"] > 0 and o.get("evidencia_orden"):
            orders[(o.get("serie"),o["orden_ola"])].add(o["id_ola"])
    for o in observations:
        f=o["fila"]; reasons=[]; notes=[]
        primary=dup.get(f) or o.get("duplicado_de")
        x=dict(o,recuperado=valid_value(o),comparable=False,elegible=False,admisible=False,motivos_v7=reasons,notas_v7=notes,principal=primary)
        audit.append(x)
        if primary or o.get("estado_origen")=="duplicado_confirmado": reasons.append("duplicado_confirmado")
        if f in TEMPORAL or o.get("inconsistencia_temporal"): reasons.append("inconsistencia_temporal")
        if o.get("estado_origen")=="posible_duplicado": reasons.append("posible_duplicado")
        if not x["recuperado"]: reasons.append("valor_unidad")
        if o.get("rol") not in ROLES: reasons.append("fuera_ambito")
        if o.get("retrospectiva"): reasons.append("retrospectiva")
        if not valid_month(o) or not present(o.get("evidencia_mes_nominal")): reasons.append("mes_nominal_no_acreditado")
        if not all(present(o.get(k)) for k in ("serie","id_ola","evidencia_identidad")): reasons.append("identidad_no_acreditada")
        if not o.get("universo_acreditado") or not present(o.get("universo")) or not present(o.get("universo_id")): reasons.append("universo_no_acreditado")
        if not all(present(o.get(k)) for k in FIELDS) or not present(o.get("evidencia_equivalencia")): reasons.append("instrumento_denominador_metodologia_no_acreditados")
        if type(o.get("orden_ola")) is not int or o["orden_ola"]<1 or not present(o.get("evidencia_orden")): reasons.append("orden_ola_no_acreditado")
        elif len(orders[(o.get("serie"),o["orden_ola"])])!=1: reasons.append("orden_ola_ambiguo")
        reserves=list(o.get("reserva") or [])
        if f in PULSO and o.get("serie")=="Pulso Research" and o.get("rol")==("img_pos" if f==2541 else "img_neg") and str(o.get("resultado")).replace(",",".") in (("36.4",) if f==2541 else ("61","61.0")):
            notes.append("pregunta literal no disponible; excepción V7 sin dispensa de continuidad ni pares")
            reserves=[r for r in reserves if r!="Redacción literal de pregunta no acreditada"]
        if reserves: reasons.append("reserva_pendiente")
        if not reasons:
            x["comparable"]=True
            groups[(o["serie"],o["rol"])].append(x)
            cells[(o["serie"],o["rol"],int(o["anio"]),int(o["mes_nominal"]))].append(x)
    for xs in cells.values():
        if len(xs)>1:
            for x in xs:
                x["comparable"]=False; x["motivos_v7"].append("colision_mensual")
    for xs in groups.values():
        run=[]; last=None; signature=None; last_month=None
        for x in sorted(xs,key=lambda x:x["orden_ola"]):
            sig=tuple(x[k] for k in FIELDS)
            month=(int(x["anio"]),int(x["mes_nominal"]))
            if not x["comparable"] or last is None or x["orden_ola"]!=last+1 or sig!=signature or month<=last_month: run=[]
            if x["comparable"]:
                run.append(x)
                if len(run)>=3:
                    for a in run: a["elegible"]=a["admisible"]=True
            last=x["orden_ola"]; signature=sig; last_month=month
    for x in audit:
        if x["comparable"] and not x["elegible"]: x["motivos_v7"].append("menos_de_tres_olas_equivalentes")
    by_ola=defaultdict(list)
    for x in audit:
        if x["admisible"]: by_ola[(x["serie"],x["id_ola"])].append(x)
    pairs=[]
    for (serie,ola),xs in sorted(by_ola.items()):
        for i,g in [("img_pos","gest_aprob"),("img_neg","gest_desaprob")]:
            a=[x for x in xs if x["rol"]==i]; b=[x for x in xs if x["rol"]==g]
            if len(a)==len(b)==1 and a[0]["universo_id"]==b[0]["universo_id"] and a[0]["denominador_id"]==b[0]["denominador_id"] and str(a[0]["anio"])==str(b[0]["anio"]) and int(a[0]["mes_nominal"])==int(b[0]["mes_nominal"]) and a[0]["fila"] not in PULSO:
                pairs.append({"serie":serie,"ola":ola,"filas":[a[0]["fila"],b[0]["fila"]]})
    return {"estado":"candidato_no_publicable","auditoria":audit,"pares":pairs,"motivos":dict(Counter(m for x in audit for m in x["motivos_v7"]))}
