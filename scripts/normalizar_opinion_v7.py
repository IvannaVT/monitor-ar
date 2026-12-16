"""Normalize existing evidence without inventing accreditation. Offline candidate only."""
import json, csv, argparse
from collections import Counter
from pathlib import Path
from opinion_v7 import evaluate, ROLES

def normalize(capture, overlay):
    rows=[]
    for original in capture["observaciones"]:
        o=dict(original)
        # Capture is an antecedent, not proof of the additional V7 metadata.
        # Only explicitly reviewed evidence may be supplied by the overlay.
        approved=overlay.get(str(o["fila"]),{})
        permitted={"id_ola","fila_n1","evidencia_mes_nominal","evidencia_identidad","universo_id","pregunta_id","denominador_id","metodologia_id","instrumento_id","evidencia_equivalencia","orden_ola","evidencia_orden"}
        if set(approved)-permitted: raise ValueError("Overlay cannot change source values or reserves")
        if ("id_ola" in approved or "fila_n1" in approved) and not approved.get("evidencia_identidad"): raise ValueError("Identity overlay requires evidence")
        if approved.get("fila_n1") != o.get("fila_n1") and "fila_n1" in approved: o["fila_n1_anterior"]=o.get("fila_n1")
        o.update(approved)
        rows.append(o)
    return rows

def run(capture, overlay, duplicates):
    obs=normalize(capture,overlay)
    result=evaluate(obs,{int(k):v for k,v in duplicates.items()})
    scoped=[x for x in result["auditoria"] if x.get("rol") in ROLES]
    result["resumen"]={"captura":len(obs),"en_ambito":len(scoped),"comparables":sum(x["comparable"] for x in scoped),"elegibles":sum(x["elegible"] for x in scoped),"admisibles":sum(x["admisible"] for x in scoped),"pares":len(result["pares"]),"motivos_no_excluyentes":dict(Counter(m for x in scoped for m in x["motivos_v7"]))}
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("capture",type=Path); p.add_argument("--overlay",type=Path); p.add_argument("--duplicates",type=Path)
    a=p.parse_args()
    read=lambda p:json.loads(p.read_text(encoding="utf-8")) if p else {}
    print(json.dumps(run(read(a.capture),read(a.overlay),read(a.duplicates)),ensure_ascii=False,indent=2))
