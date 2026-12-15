#!/usr/bin/env python3
"""Proyección P2 estricta, aislada de los datos publicados. No altera maestros."""
import csv, json, re, sys, unicodedata
from collections import defaultdict, Counter
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"data/bases/opinion_p2_captura_20261215.json"
ROLES={"img_pos":("IMG","pos"),"img_neg":("IMG","neg"),
       "gest_aprob":("GESTION","aprob"),"gest_desaprob":("GESTION","desaprob")}
MESES=["Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"]

def norm(s):
    return " ".join(re.sub(r"[^a-z0-9]+"," ",unicodedata.normalize("NFKD",s or "").encode("ascii","ignore").decode().lower()).split())

def mes_publicacion(s):
    if not s or not re.fullmatch(r"\d{4}-\d{2}(-\d{2})?",s): return None
    try:
        d=date.fromisoformat(s if len(s)==10 else s+"-01")
    except ValueError: return None
    return f"{MESES[d.month-1]}-{str(d.year)[-2:]}"

def numeric(s):
    try:
        v=Decimal(str(s).replace(",","."))
        return v if v.is_finite() and Decimal(0)<=v<=Decimal(100) else None
    except (InvalidOperation,ValueError): return None

def value(v):
    return int(v) if v==v.to_integral_value() else float(v)

def universo_valido(o):
    u=norm(o.get("universo"))
    return bool(o.get("universo_acreditado") and u and not re.search(
        r"\b(no informado|pendiente|sin dato|no consta|no especific|no disponible|no detall|no aplica|no consign)",u))

def categoria_valida(o):
    # No deducir roles de una pregunta distinta a la registrada. Conservar
    # valoración y aprobación como composiciones separadas.
    if o.get("rol") not in ROLES: return False
    p=norm(o.get("pregunta")); c=norm(o.get("categoria"))
    return bool(c and ((p and not re.search(r"no informado|sin dato|pendiente",p)) or o.get("etiqueta_medida_acreditada")))

def estado(o):
    if o.get("duplicado_de") or o.get("estado_origen")=="duplicado_confirmado":
        return "excluido_duplicado","Duplicado confirmado; conservar en auditoría"
    if o.get("estado_origen")=="posible_duplicado":
        return "pendiente_identidad","Posible duplicado; no elegir por fila o valor"
    if numeric(o.get("resultado")) is None or norm(o.get("unidad")) not in ("porcentaje","porcentual") and o.get("unidad")!="%":
        return "pendiente_valor","Valor o unidad no validable"
    if not mes_publicacion(o.get("publicacion_original")) or not o.get("evidencia_publicacion"):
        return "pendiente_publicacion","Publicación original no acreditada"
    if o.get("retrospectiva"):
        return "retrospectiva_con_reserva","Informe retrospectivo; no es una ola de diciembre"
    if not o.get("id_ola") or not o.get("fila_n1"):
        return "pendiente_identidad","Identidad documental/ola no acreditada"
    if not categoria_valida(o):
        return "pendiente_pregunta","Pregunta/categoría no acreditada"
    if o.get("reserva") or not universo_valido(o) or o.get("medida")=="gestion_no_clasificada":
        return "candidato_con_reserva","Revisión humana de reservas; no publicación automática"
    return "candidato_sin_reserva","Admisión técnica, no autorización de publicación"

def generar(captura, anterior):
    if captura.get("version")!=1: raise ValueError("Esquema P2 desconocido")
    obs=captura["observaciones"]
    filas={o["fila"] for o in obs}
    if len(filas)!=len(obs): raise ValueError("Localizadores duplicados en captura")
    audit=[]; grupos=defaultdict(list); retrospectivas=[]
    for o in obs:
        st,mot=estado(o)
        x=dict(o,estado_p2=st,motivo_p2=mot,mes_publicacion=mes_publicacion(o.get("publicacion_original")))
        audit.append(x)
        if st=="retrospectiva_con_reserva":
            retrospectivas.append(x)
        if st in ("candidato_sin_reserva","candidato_con_reserva"):
            grupos[(o["serie"],o["rol"],x["mes_publicacion"])].append(x)
    celdas=[]; colisiones=[]
    for (serie,rol,mes),xs in sorted(grupos.items()):
        if len(xs)!=1:
            # Incluso el mismo valor y documento no prueban duplicidad sin decisión.
            colisiones.append(dict(serie=serie,rol=rol,mes=mes,filas=[x["fila"] for x in xs],
                motivo="Más de una observación candidata para la misma celda; conservar todas, no elegir"))
            for x in xs: x["estado_p2"]="colision_mensual"; x["motivo_p2"]="Más de una observación candidata"
            continue
        x=xs[0]
        celdas.append(dict(serie=serie,rol=rol,mes=mes,valor=value(numeric(x["resultado"])),
            fila=x["fila"],id_ola=x["id_ola"],publicacion=x["publicacion_original"],
            estado=x["estado_p2"],medida=x["medida"],reserva=x["reserva"]))
    # Series estrictas: solo observaciones individuales sin reserva. Candidatas
    # con reserva quedan visibles en el reporte de revisión, no en el gráfico.
    eje=sorted({c["mes"] for c in celdas}|set(anterior.get("MI",[]))|set(anterior.get("MG",[])),
        key=lambda m:(int(m[-2:]),MESES.index(m[:3])))
    out={"IMG":{},"GESTION":{}}
    for c in celdas:
        if c["estado"]!="candidato_sin_reserva": continue
        group,field=ROLES[c["rol"]]
        name=c["serie"] if group=="IMG" or c["medida"]=="aprobacion_gestion" else c["serie"]+" · valoración"
        if name not in out[group]:
            fields=("pos","neg") if group=="IMG" else ("aprob","desaprob")
            out[group][name]={f:[None]*len(eje) for f in fields}
        out[group][name][field][eje.index(c["mes"])]=c["valor"]
    # PARES únicamente dentro de identidad de ola acreditada, nunca por mes,
    # porcentaje o similitud de nombres. Conservar faltantes y reservas.
    por_ola=defaultdict(list)
    for x in audit:
        if x.get("id_ola") and x.get("rol") in ROLES and x["estado_p2"]!="excluido_duplicado":
            por_ola[(x["serie"],x["id_ola"])].append(x)
    pares=[]; audit_pares=[]
    for (serie,ola),xs in sorted(por_ola.items()):
        por_rol=defaultdict(list)
        for x in xs: por_rol[x["rol"]].append(x)
        for panel,ri,rg in [("fav","img_pos","gest_aprob"),("des","img_neg","gest_desaprob")]:
            a,b=por_rol[ri],por_rol[rg]
            if not a and not b: continue
            rec=dict(serie=serie,id_ola=ola,panel=panel,filas_imagen=[x["fila"] for x in a],
                     filas_gestion=[x["fila"] for x in b],estado="excluido")
            if len(a)!=1 or len(b)!=1:
                rec["motivo"]="Par incompleto o múltiples observaciones de un rol"
            else:
                i,g=a[0],b[0]
                if i["estado_p2"]!="candidato_sin_reserva" or g["estado_p2"]!="candidato_sin_reserva":
                    rec["motivo"]="Admisión individual pendiente o con reserva"
                elif not universo_valido(i) or not universo_valido(g) or norm(i["universo"])!=norm(g["universo"]):
                    rec["motivo"]="Universo no acreditado o distinto"
                elif i["publicacion_original"]!=g["publicacion_original"]:
                    rec["motivo"]="Publicación incompatible"
                elif g["medida"]!="aprobacion_gestion" and not (i.get("equivalencia_par_acreditada") and i.get("equivalencia_par_acreditada")==g.get("equivalencia_par_acreditada") and i.get("evidencia_equivalencia_par") and g.get("evidencia_equivalencia_par")):
                    rec["motivo"]="Valoración de gestión no equiparada automáticamente con aprobación"
                else:
                    rec.update(estado="candidato_sin_reserva",motivo="Coincidencia documental, temporal y de universo",
                        mes=i["mes_publicacion"],imagen=value(numeric(i["resultado"])),gestion=value(numeric(g["resultado"])),
                        gap=value(numeric(g["resultado"])-numeric(i["resultado"])),fila_img=i["fila"],fila_ges=g["fila"],
                        medida_gestion=g["medida"],equivalencia=g.get("evidencia_equivalencia_par"))
                    pares.append(rec.copy())
            audit_pares.append(rec)
    # No estimar cambios entre olas sin acreditación explícita de continuidad
    # y equivalencia de preguntas/denominadores. No saltar olas incompletas.
    # Se mantiene la auditoría disponible para la próxima validación selectiva.
    legacy=[]
    for group,axis,fields in [("IMG","MI",("pos","neg")),("GESTION","MG",("aprob","desaprob"))]:
        for cons,ser in anterior[group].items():
            for f in fields:
                for mes,v in zip(anterior[axis],ser.get(f,[])):
                    if v is None: continue
                    new=out[group].get(cons,{}).get(f,[None]*len(eje))[eje.index(mes)]
                    if new!=v:
                        legacy.append(dict(grupo=group,consultora=cons,campo=f,mes_anterior=mes,
                            valor_anterior=v,valor_candidato=new,
                            estado="revision_de_impacto",motivo="No promover retiros/reubicaciones de históricos sin revisión"))
    return {"estado":"candidato_P2_no_publicable","corte":captura["corte"],
            "MI":eje,"MG":eje,**out,
            "PARES":{"pares":pares,"auditoria":audit_pares,"cambios":[],"motivo_sin_cambios":"Continuidad y equivalencia entre olas aún no acreditadas"},
            "celdas_candidatas":celdas,"retrospectivas_QSocial":retrospectivas,
            "colisiones":colisiones,"auditoria":audit,"impacto_historico":legacy,
            "control":{"observaciones":len(obs),"estados":dict(Counter(x["estado_p2"] for x in audit)),
                       "pares_sin_reserva":len(pares),"pares_evaluados":len(audit_pares),
                       "celdas_sin_reserva":sum(c["estado"]=="candidato_sin_reserva" for c in celdas),
                       "celdas_con_reserva":sum(c["estado"]=="candidato_con_reserva" for c in celdas),
                       "colisiones":len(colisiones),"impactos_historicos":len(legacy),
                       "lote":captura["lote"]}}

def main(anterior=None,destino=None):
    anterior=anterior or json.loads((ROOT/"data/radar_data.json").read_text(encoding="utf-8"))
    captura=json.loads(SOURCE.read_text(encoding="utf-8"))
    d=generar(captura,anterior)
    dest=Path(destino) if destino else ROOT/"artifacts/opinion_p2"
    dest.mkdir(parents=True,exist_ok=True)
    (dest/"opinion_p2_candidato.json").write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (dest/"control.json").write_text(json.dumps(d["control"],ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (dest/"impacto_historico.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["grupo","consultora","campo","mes_anterior","valor_anterior","valor_candidato","estado","motivo"])
        w.writeheader();w.writerows(d["impacto_historico"])
    print(json.dumps(d["control"],ensure_ascii=False))
    return d

if __name__=="__main__": main()
