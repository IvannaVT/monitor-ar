"""Read-only diagnostic of current IMG/GESTION mapping; no production promotion."""
import csv,json
from pathlib import Path
from collections import Counter
from opinion_v7 import TEMPORAL,DUPLICATES

def report(root):
    root=Path(root)
    mapping=json.loads((root/"data/radar_mapping.json").read_text(encoding="utf-8"))
    data=json.loads((root/"data/radar_data.json").read_text(encoding="utf-8"))
    with (root/"data/bases/nivel2_extracto_radar.tsv").open(encoding="utf-8",newline="") as f:
        n2={int(r["fila"]):r for r in csv.DictReader(f,delimiter="\t")}
    rows=[]
    for a in mapping["asignaciones"]:
        if not a["ruta"].startswith(("IMG.","GESTION.")): continue
        f=a.get("fila")
        r=n2.get(f,{})
        motivos=[]
        if f in TEMPORAL: motivos.append("inconsistencia_temporal")
        if f in DUPLICATES: motivos.append("duplicado_confirmado")
        if f==2478: motivos.append("cotejar_duplicado_P2_2525")
        if not f: motivos.append("conciliar_fuente_complementaria")
        elif not r: motivos.append("sin_extracto_N2")
        if a.get("mes_por_campo"): motivos.append("asignacion_por_campo")
        rows.append(dict(ruta=a["ruta"],fila=f,fuente=a.get("fuente_complementaria"),valor=r.get("resultado"),motivos=motivos,estado="revision_pendiente_no_certifica_elegibilidad"))
    base={}
    for group,fields in (("IMG",("pos","neg")),("GESTION",("aprob","desaprob"))):
        base[group]={"consultoras":len(data[group]),"celdas":sum(v is not None for s in data[group].values() for k in fields for v in s.get(k,[]))}
    return {"estado":"diagnostico_no_publicable","base":base,"asignaciones":len(rows),"motivos":dict(Counter(m for r in rows for m in r["motivos"])),"detalle":rows}

if __name__=="__main__":
    print(json.dumps(report(Path(__file__).resolve().parents[1]),ensure_ascii=False,indent=2))
