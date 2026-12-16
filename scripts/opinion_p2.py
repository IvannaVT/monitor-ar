#!/usr/bin/env python3
"""Proyección P2 estricta, aislada de los datos publicados. No altera maestros."""
import csv, json, re, sys, unicodedata
from collections import defaultdict, Counter
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"data/bases/opinion_p2_captura_20261215.json"
MAPPING=ROOT/"data/radar_mapping.json"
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

def mes_nominal(o):
    """Mes de portada consignado en captura; nunca campo ni publicación."""
    m, a = str(o.get("mes_nominal","")), str(o.get("anio",""))
    if not re.fullmatch(r"\d{1,2}",m) or not re.fullmatch(r"\d{4}",a):
        return None
    n=int(m)
    return f"{MESES[n-1]}-{a[-2:]}" if 1<=n<=12 else None

def cargar_captura():
    captura=json.loads(SOURCE.read_text(encoding="utf-8"))
    cfg=json.loads(MAPPING.read_text(encoding="utf-8"))["opinion_p2_nominal"]
    obs=captura["observaciones"]
    por_fila={o["fila"]:o for o in obs}
    alta=cfg["alta"]
    if alta["fila"] in por_fila: raise ValueError("Alta P2 ya presente")
    nuevo=dict(por_fila[alta["plantilla"]])
    nuevo.update({k:v for k,v in alta.items() if k not in ("plantilla","nota")})
    nuevo["evidencia_incremental"]=alta["nota"]
    obs.append(nuevo); por_fila[nuevo["fila"]]=nuevo
    for f, principal in cfg["duplicados_confirmados"].items():
        if int(f) in por_fila:
            o=por_fila[int(f)]
            o.update(duplicado_de=principal,estado_origen="duplicado_confirmado")
            o["evidencia_duplicado"]="Marca AD autorizada 14/15-12; ver transferencia y bitácora"
    for g in cfg["identidades_documentales"]:
        for f in g["filas"]:
            o=por_fila[f]
            if o["fila_n1"]!=g["n1"]:
                if "relink_desde" not in g or o["fila_n1"]!=g["relink_desde"]:
                    raise ValueError(f"Identidad N1 discrepante: {f}")
                o["fila_n1_anterior"]=o["fila_n1"]
                o["fila_n1"]=g["n1"]
            o["id_ola"]=g["id_ola"]
            o["evidencia_identidad"]=g.get("evidencia","N1/N2 y archivo coincidentes en relectura selectiva 15/12")
    # Cerrar solo reservas expresamente resueltas por ficha de edición propia.
    # No rellenar campos históricos ni extrapolar universo/fecha de otra ola.
    for f, cerradas in cfg.get("reservas_cerradas_por_vinculo",{}).items():
        o=por_fila[int(f)]
        if not o.get("id_ola") or not set(cerradas).issubset(o["reserva"]):
            raise ValueError(f"Cierre de reserva sin evidencia o antecedente: {f}")
        o["reservas_cerradas_por_vinculo"]=cerradas
        o["reserva"]=[x for x in o["reserva"] if x not in cerradas]
    for f, reservas in cfg["reservas_adicionales"].items():
        o=por_fila[int(f)]
        o["reserva"]=list(dict.fromkeys(o["reserva"]+reservas))
    # Evidencia transferida por Claude: verificar el valor original antes de
    # ajustar solo la clasificación analítica del candidato, no la fuente N2.
    cierre=cfg.get("cierre_documental_2123",{})
    for f,info in cierre.get("filas",{}).items():
        o=por_fila[int(f)]
        if numeric(o["resultado"])!=numeric(info["valor"]):
            raise ValueError(f"Cierre documental discrepa de captura: {f}")
        o["evidencia_cierre_documental"]=info["evidencia"]
        if info.get("metadatos_maestro_verificados"):
            o["metadatos_maestro_verificados"]=info["metadatos_maestro_verificados"]
        if "medida" in info:
            o["medida_anterior"]=o["medida"]
            o["medida"]=info["medida"]
    # Cotejo de la titular: mantener valor original y guardar evidencia de
    # cada incidencia; solo transcribir pregunta cuando está en captura.
    for f,info in cfg.get("verificaciones_visuales_ivanna",{}).get("filas",{}).items():
        o=por_fila[int(f)]
        if numeric(o["resultado"])!=numeric(info["valor"]):
            raise ValueError(f"Cotejo visual discrepa de captura: {f}")
        o["evidencia_visual_ivanna"]=info["nota"]
        if "pregunta" in info:
            o["pregunta_anterior"]=o["pregunta"]
            o["pregunta"]=info["pregunta"]
        cerradas=info.get("reservas_cerradas",[])
        if not set(cerradas).issubset(o["reserva"]):
            raise ValueError(f"Reserva visual no registrada: {f}")
        if cerradas:
            o["reservas_cerradas_visual"]=cerradas
            o["reserva"]=[x for x in o["reserva"] if x not in cerradas]
    # Alias técnicos: los IDs originales se preservan; producto y medida siguen separados.
    for o in obs:
        aliases=cfg["alias_indicador"].get(o["serie"],{})
        o["id_indicador_canonico"]=aliases.get(o["id_indicador"],o["id_indicador"])
        o["id_informe_canonico"]=o["id_informe"]
        for pref, nuevo_pref in cfg["alias_informe"].items():
            if o["id_informe"].startswith(pref):
                o["id_informe_canonico"]=nuevo_pref+o["id_informe"][len(pref):]
    captura["mapping_nominal"]=cfg
    return captura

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
    if not mes_nominal(o):
        return "pendiente_mes_nominal","Mes nominal o año no acreditado"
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
        x=dict(o,estado_p2=st,motivo_p2=mot,mes_referencia=mes_nominal(o),mes_publicacion=mes_publicacion(o.get("publicacion_original")))
        audit.append(x)
        if st=="retrospectiva_con_reserva":
            retrospectivas.append(x)
        if st in ("candidato_sin_reserva","candidato_con_reserva"):
            grupos[(o["serie"],o["rol"],x["mes_referencia"],o["medida"])].append(x)
    celdas=[]; colisiones=[]
    for (serie,rol,mes,medida),xs in sorted(grupos.items()):
        if len(xs)!=1:
            # Incluso el mismo valor y documento no prueban duplicidad sin decisión.
            colisiones.append(dict(serie=serie,rol=rol,mes=mes,medida=medida,filas=[x["fila"] for x in xs],
                motivo="Más de una observación candidata para la misma celda; conservar todas, no elegir"))
            for x in xs: x["estado_p2"]="colision_mensual"; x["motivo_p2"]="Más de una observación candidata"
            continue
        x=xs[0]
        celdas.append(dict(serie=serie,rol=rol,mes=mes,valor=value(numeric(x["resultado"])),
            fila=x["fila"],id_ola=x["id_ola"],publicacion=x["publicacion_original"],
            estado=x["estado_p2"],medida=x["medida"],reserva=x["reserva"]))
    # Series estrictas: solo observaciones individuales sin reserva. Candidatas
    # con reserva quedan visibles en el reporte de revisión, no en el gráfico.
    eje=sorted({c["mes"] for c in celdas}|set(anterior.get("MI",[]))|set(anterior.get("MG",[]))|set(captura.get("mapping_nominal",{}).get("ejes",{}).values()),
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
                elif i["mes_referencia"]!=g["mes_referencia"]:
                    rec["motivo"]="Mes nominal incompatible"
                elif g["medida"]!="aprobacion_gestion" and not (i.get("equivalencia_par_acreditada") and i.get("equivalencia_par_acreditada")==g.get("equivalencia_par_acreditada") and i.get("evidencia_equivalencia_par") and g.get("evidencia_equivalencia_par")):
                    rec["motivo"]="Valoración de gestión no equiparada automáticamente con aprobación"
                else:
                    rec.update(estado="candidato_sin_reserva",motivo="Coincidencia documental, temporal y de universo",
                        mes=i["mes_referencia"],imagen=value(numeric(i["resultado"])),gestion=value(numeric(g["resultado"])),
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
                        alterno=out[group].get(cons+" · valoración",{}).get(f,[None]*len(eje))[eje.index(mes)] if group=="GESTION" else None
                        legacy.append(dict(grupo=group,consultora=cons,campo=f,mes_anterior=mes,
                            valor_anterior=v,valor_candidato=new,valor_serie_valoracion=alterno,
                            estado="revision_de_impacto",motivo="Coincide en valoración diferenciada" if alterno==v else "No promover retiros/reubicaciones de históricos sin revisión"))
    mapping=captura.get("mapping_nominal",{})
    audit_by_row={x["fila"]:x for x in audit}
    revision_mapping=[]
    for m in mapping.get("mapeo_proyeccion",[]):
        for cat, rol in (("positiva","gest_aprob"),("negativa","gest_desaprob")):
            x=audit_by_row[m[cat]]
            if x["serie"]!="Proyección" or x["rol"]!=rol or x["mes_referencia"]!=m["mes"]:
                raise ValueError(f"Mapping candidato incompatible: {x['fila']}")
            revision_mapping.append(dict(serie=x["serie"],mes=m["mes"],categoria=cat,
                fila=x["fila"],valor=x["resultado"],estado=x["estado_p2"],reservas=x["reserva"]))
    return {"estado":"candidato_P2_no_publicable","corte":captura["corte"],
            "criterio_temporal":"mes_nominal_portada","revision_mapping":revision_mapping,
            "dependencias_pendientes":mapping.get("dependencias",{}),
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
    captura=cargar_captura()
    d=generar(captura,anterior)
    dest=Path(destino) if destino else ROOT/"artifacts/opinion_p2"
    dest.mkdir(parents=True,exist_ok=True)
    (dest/"opinion_p2_candidato.json").write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (dest/"control.json").write_text(json.dumps(d["control"],ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (dest/"impacto_historico.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["grupo","consultora","campo","mes_anterior","valor_anterior","valor_candidato","valor_serie_valoracion","estado","motivo"])
        w.writeheader();w.writerows(d["impacto_historico"])
    print(json.dumps(d["control"],ensure_ascii=False))
    return d

if __name__=="__main__": main()
