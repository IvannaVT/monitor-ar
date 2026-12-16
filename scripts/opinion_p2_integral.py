#!/usr/bin/env python3
"""Candidato de revisión de cinco paneles. No modifica radar_data ni el sitio."""
import copy, hashlib, html, json
from collections import defaultdict, Counter
from pathlib import Path
import opinion_p2 as p

ROOT=Path(__file__).resolve().parents[1]
KEY="OPINION_P2_REVISION"
PALETTE=["#2369a8","#ac6134","#437f67","#8456a4","#b5435a","#5f7390","#987322","#3f8590"]
GROUPS={"IMG":("pos","neg"),"GESTION":("aprob","desaprob")}
LABELS={("IMG","pos"):"Imagen positiva",("IMG","neg"):"Imagen negativa",("GESTION","aprob"):"Aprobación / valoración favorable",("GESTION","desaprob"):"Desaprobación / valoración desfavorable"}

def digest(x):
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def nombre(c):
    g,f=p.ROLES[c["rol"]]
    return c["serie"] if g=="IMG" or c["medida"]=="aprobacion_gestion" else c["serie"]+" · valoración"

def adaptar(anterior,d):
    eje=d["MI"]
    if eje!=d["MG"]: raise ValueError("Ejes distintos")
    audit={x["fila"]:x for x in d["auditoria"]}
    visibles=[c for c in d["celdas_candidatas"] if c["estado"]=="candidato_sin_reserva"]
    # Cada celda debe tener una única fuente; no permitir que dos medidas
    # diferentes confluyan silenciosamente en una serie visual.
    lookup={}
    for c in visibles:
        g,f=p.ROLES[c["rol"]]; k=(g,nombre(c),f,c["mes"])
        if k in lookup: raise ValueError(f"Colisión de presentación {k}")
        lookup[k]=c
    series={}
    for g,fs in GROUPS.items():
        series[g]={}
        for i,(n,s) in enumerate(sorted(d[g].items())):
            base=n.removesuffix(" · valoración")
            old=anterior[g].get(base,{})
            color=old.get("color") or PALETTE[i%len(PALETTE)]
            # La serie estricta no incorpora valores heredados.
            series[g][n]={"color":color,**{f:list(s[f]) for f in fs}}
            for f in fs:
                for m,v in zip(eje,s[f]):
                    c=lookup.get((g,n,f,m))
                    if v is not None and (not c or c["valor"]!=v): raise ValueError("Celda sin trazabilidad")
    for k,c in lookup.items():
        g,n,f,m=k
        if series[g][n][f][eje.index(m)]!=c["valor"]: raise ValueError("Fuente omitida")

    def audit_par(x):
        i=[audit[f] for f in x["filas_imagen"]]; g=[audit[f] for f in x["filas_gestion"]]
        meses={a["mes_referencia"] for a in i+g if a.get("mes_referencia")}
        incluido=x["estado"]=="candidato_sin_reserva"
        rec={"cons":x["serie"],"panel":x["panel"],"mes":next(iter(meses)) if len(meses)==1 else "",
             "id_ola":x["id_ola"],"estado":"incluido" if incluido else "incompleto" if not i or not g else "excluido",
             "motivo":x["motivo"],"campo_ini":"","campo_fin":"","gap":x.get("gap")}
        for pref,ls in (("img",i),("ges",g)):
            rec[pref+"_filas"]=[o["fila"] for o in ls]
            a=ls[0] if len(ls)==1 else {}
            v=p.numeric(a.get("resultado"))
            rec.update({pref+"_valor":p.value(v) if v is not None else None,pref+"_fila":a.get("fila"),
                pref+"_cat":a.get("categoria",""),pref+"_pregunta":a.get("pregunta",""),
                pref+"_universo":a.get("universo",""),pref+"_id_informe":a.get("id_informe",""),
                pref+"_informe":a.get("id_informe",""),pref+"_link":"",""+pref+"_dup":[],
                pref+"_secundaria":a.get("fuente")=="secundaria"})
        return rec
    pares=[]
    for x in d["PARES"]["pares"]:
        i,g=audit[x["fila_img"]],audit[x["fila_ges"]]
        if any(a["estado_p2"]!="candidato_sin_reserva" for a in (i,g)): raise ValueError("Par con reserva")
        pares.append({"cons":x["serie"],"panel":x["panel"],"mes":x["mes"],"imagen":x["imagen"],"gestion":x["gestion"],
            "gap":x["gap"],"fila_img":x["fila_img"],"fila_ges":x["fila_ges"],"id_ola":x["id_ola"],
            "medida_gestion":x["medida_gestion"],"campo_ini":"","campo_fin":"","link":"","nota":x.get("equivalencia") or ""})
    au=[audit_par(x) for x in d["PARES"]["auditoria"]]
    resumen={}
    for panel in ("fav","des"):
        a=[x for x in au if x["panel"]==panel]; b=[x for x in pares if x["panel"]==panel]
        falta_g=[x for x in a if x["img_filas"] and not x["ges_filas"]]
        falta_i=[x for x in a if x["ges_filas"] and not x["img_filas"]]
        resumen[panel]={"consultoras":len({x["cons"] for x in b}),"olas_pareadas":len(b),"cambios":0,
            "olas_con_alguna_medida":len(a),"incompletas":sum(x["estado"]=="incompleto" for x in a),
            "excluidas":sum(x["estado"]=="excluido" for x in a),"falta_gestion":len(falta_g),"falta_imagen":len(falta_i),
            "dato_faltante_desaprobacion":[x["cons"]+" "+x["mes"] for x in falta_g],
            "lectura":[f"{len(b)} pares individuales sin reserva. No se estiman cambios entre olas hasta acreditar continuidad."]}
    PARES={"consultoras":sorted({x["cons"] for x in pares}),"pares":pares,"auditoria":au,"resumen":resumen,
        "cambios":[],"cambios_excluidos":[],"replicas":[],"reglas":["Mes nominal acreditado; misma ola y universo; aprobación y valoración no equivalentes por defecto.","Sin cambios longitudinales hasta verificar continuidad. Sin promedios."],"fuente":"Captura P2 + overlay N1/N2","motivo_sin_cambios":d["PARES"]["motivo_sin_cambios"]}
    # Evolución solo de indicadores del alcance: las demás tablas se preservan
    # en EVOL histórico y no se recalculan sin autorización.
    ev=[]
    for g,fs in GROUPS.items():
        for f in fs:
            filas=[]
            for n in sorted(series[g]):
                celdas={}
                for m in eje:
                    c=lookup.get((g,n,f,m))
                    if c:
                        a=audit[c["fila"]]
                        celdas[m]={"v":c["valor"],"fila":c["fila"],"base":"nivel2_indicadores","unidad":"%",
                            "id_informe":a["id_informe"],"id_indicador":a["id_indicador"],"estado":c["estado"]}
                if celdas: filas.append({"etiqueta":n+" · "+LABELS[g,f],"consultora":n,"celdas":celdas,"n":len(celdas),"delta":None,
                    "evidencia":"Sin reserva en candidato","nota":"No se calcula variación sin continuidad acreditada"})
            ev.append({"titulo":LABELS[g,f],"modulo":"Imagen y gestión","meses":eje,"filas":filas,"nota":"Candidato nominal; sin deltas."})
    # CROSS existente es Isasi. Solo se trazan meses en que el par está admitido.
    cross={k:{"label":l,"color":anterior["CROSS"][k]["color"],"data":[None]*len(eje)} for k,l in
        (("imgPos","Imagen positiva · Isasi"),("gestAprob","Aprobación · Isasi"),("imgNeg","Imagen negativa · Isasi"),("gestDesaprob","Desaprobación · Isasi"))}
    for x in pares:
        if x["cons"]!="Isasi": continue
        k,l=("imgPos","gestAprob") if x["panel"]=="fav" else ("imgNeg","gestDesaprob")
        j=eje.index(x["mes"]);cross[k]["data"][j]=x["imagen"];cross[l]["data"][j]=x["gestion"]
    control=copy.deepcopy(d["control"])
    control.update({"historial_sha256":digest(anterior),"celdas_con_traza":len(lookup),"pares_adaptados":len(pares),"estado":"revision_no_publicable"})
    vista={"MI":eje,"MG":eje,**series,"PARES":PARES,"EVOL":{"imagen":ev},"CROSS_MES":eje,"CROSS":cross,
        "control":control,"impacto_historico":d["impacto_historico"],"retrospectivas_QSocial":d["retrospectivas_QSocial"],
        "reservas":[c for c in d["celdas_candidatas"] if c["estado"]=="candidato_con_reserva"],
        "pendientes":[{"fila":a["fila"],"serie":a["serie"],"mes":a["mes_referencia"],"estado":a["estado_p2"],"motivo":a["motivo_p2"],"reserva":a["reserva"]} for a in d["auditoria"] if a["estado_p2"].startswith("pendiente")],
        "trazabilidad":[{"grupo":k[0],"serie":k[1],"campo":k[2],"mes":k[3],"fila":c["fila"],"valor":c["valor"],"id_ola":c["id_ola"]} for k,c in sorted(lookup.items())],
        "leyenda":"Candidato técnico no publicable. Histórico íntegro separado. La ausencia de una celda no es retiro autorizado."}
    integral=copy.deepcopy(anterior);integral[KEY]=vista
    return integral

def main():
    anterior=json.loads((ROOT/"data/radar_data.json").read_text(encoding="utf-8"))
    d=p.generar(p.cargar_captura(),anterior)
    integral=adaptar(anterior,d)
    dest=ROOT/"artifacts/opinion_p2"
    dest.mkdir(parents=True,exist_ok=True)
    (dest/"radar_revision_integral.json").write_text(json.dumps(integral,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (dest/"revision_opinion.html").write_text(render(integral),encoding="utf-8")
    print(json.dumps(integral[KEY]["control"],ensure_ascii=False))
    return integral

def esc(x):
    return html.escape(str(x if x is not None else ""),quote=True)

def fmt(x):
    if x is None: return "—"
    return (str(x).replace(".",",") if isinstance(x,(int,float)) else esc(x))

def table(headers,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+esc(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+fmt(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'

def chart(eje,series,field):
    # SVG nativo: segmentos solo entre meses contiguos con cifra. No deltas
    # ni inferencias; discontinuidades explícitas. El detalle exacto está debajo.
    w,h=840,230; x0=45;y0=15; pw=770;ph=175
    def xy(j,v): return (x0+pw*j/max(1,len(eje)-1),y0+ph*(100-v)/100)
    out=['<svg viewBox="0 0 840 230" role="img" aria-label="Series por mes nominal; huecos sin conectar">']
    for v in (0,25,50,75,100):
        _,y=xy(0,v);out.append(f'<path d="M45 {y} H815" stroke="#dce3ea"/><text x="39" y="{y+4}" text-anchor="end">{v}</text>')
    for j,m in enumerate(eje):
        x,_=xy(j,0);out.append(f'<text x="{x}" y="213" text-anchor="middle">{esc(m)}</text>')
    active=[(n,s) for n,s in series.items() if any(v is not None for v in s[field])]
    legend=[]
    for i,(n,s) in enumerate(active):
        col=PALETTE[i%len(PALETTE)];legend.append(f'<span><i style="background:{col}"></i>{esc(n)}</span>')
        # No conectamos puntos: continuidad longitudinal aún no acreditada.
        for j,v in enumerate(s[field]):
            if v is None: continue
            x,y=xy(j,v);out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{col}"><title>{esc(n)} · {esc(eje[j])} · {fmt(v)}%</title></circle>')
    out.append('</svg>')
    return ''.join(out)+'<div class="legend">'+''.join(legend)+'</div>'

def render(integral):
    d=integral[KEY];eje=d["MI"];c=d["control"]
    parts=['<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Monitor AR · Revisión P2.4</title><style>']
    parts.append("""*{box-sizing:border-box}body{margin:0;background:#f3f5f8;color:#152938;font:15px/1.55 system-ui,sans-serif}header,main{max-width:1140px;margin:auto;padding:24px}header{padding-bottom:6px}h1{font-size:clamp(24px,4vw,36px);margin:6px 0}h2{margin:0 0 12px;font-size:22px}h3{font-size:16px;margin:20px 0 8px}p{max-width:85ch}.tag{color:#8c4b0b;font-weight:700;letter-spacing:.08em;font-size:12px}.notice{background:#fff2d9;border-left:4px solid #c78127;padding:12px 16px}nav{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}nav a{background:#dfe7ef;border-radius:7px;text-decoration:none;color:#203a50;padding:7px 13px}section{background:white;border:1px solid #dce3ea;border-radius:12px;padding:20px;margin:0 0 16px}.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:8px;margin-bottom:18px}.kpi{background:white;border:1px solid #dce3ea;border-radius:10px;padding:12px}.kpi b{display:block;font-size:27px;color:#173d57}.kpi span{color:#596b7b;font-size:13px}.scroll{overflow:auto;max-width:100%}table{border-collapse:collapse;width:100%;font-size:13px;min-width:530px}td,th{padding:8px 10px;border-bottom:1px solid #e7ebf0;text-align:left;vertical-align:top}th{background:#eaf0f5;font-weight:650;white-space:nowrap}td:not(:first-child){font-variant-numeric:tabular-nums}details{margin:12px 0}summary{cursor:pointer;font-weight:650;padding:8px 0}svg{display:block;width:100%;max-width:840px;height:auto;font-size:11px;fill:#506170}.legend{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12px;margin-bottom:10px}.legend span{display:flex;align-items:center;gap:5px}.legend i{width:9px;height:9px;border-radius:50%}.sub{color:#596b7b;font-size:13px}@media(max-width:600px){header,main{padding:12px}section{padding:12px}.kpis{grid-template-columns:repeat(2,1fr)}.scroll table{min-width:580px}}""")
    parts.append('</style><header><div class="tag">REVISIÓN INTERNA · NO PUBLICABLE</div><h1>Monitor AR · Imagen y gestión</h1><p>Mes nominal de portada · Corte 15/12/2026 · Candidato técnico de cinco paneles</p><div class="notice">Solo cifras admitidas sin reserva en el candidato. El histórico publicado se conserva íntegro y separado; los huecos no son retiros autorizados. No se calculan cambios longitudinales.</div><nav>'+''.join(f'<a href="#{k}">{l}</a>' for k,l in [('img','Imagen'),('gestion','Gestión'),('pares','Pares'),('evol','Evolución'),('cross','Cruces'),('revision','Reservas e impacto'),('historico','Histórico')])+'</nav></header><main>')
    parts.append('<div class="kpis">'+''.join(f'<div class="kpi"><b>{v}</b><span>{l}</span></div>' for v,l in [(c["observaciones"],"observaciones"),(c["celdas_sin_reserva"],"celdas sin reserva"),(c["pares_sin_reserva"],"pares sin reserva"),(c["celdas_con_reserva"],"celdas con reserva"),(c["impactos_historicos"],"diferencias históricas")])+'</div>')
    for g,anchor,titulo in [('IMG','img','1. Imagen presidencial'),('GESTION','gestion','2. Gestión nacional')]:
        parts.append(f'<section id="{anchor}"><h2>{titulo}</h2><p class="sub">Puntos observados sin líneas de continuidad. {"Aprobación y valoración se mantienen separadas por nombre de serie." if g=="GESTION" else "Sin promedio entre consultoras."}</p>')
        for f in GROUPS[g]:
            parts.append('<h3>'+LABELS[g,f]+'</h3>'+chart(eje,d[g],f)+table(['Consultora',*eje],[[n,*s[f]] for n,s in d[g].items() if any(v is not None for v in s[f])]))
        parts.append('</section>')
    parts.append('<section id="pares"><h2>3. Pares imagen–gestión</h2><p>Misma ola, universo acreditado y medida compatible. Brecha: gestión menos imagen (p.p.). No se estiman cambios entre olas.</p>'+table(['Consultora','Mes','Par','Imagen %','Gestión %','Brecha pp','N2 imagen','N2 gestión'],[[x["cons"],x["mes"],"Favorable" if x["panel"]=="fav" else "Desfavorable",x["imagen"],x["gestion"],x["gap"],x["fila_img"],x["fila_ges"]] for x in d["PARES"]["pares"]])+'<details><summary>Auditoría de pares, incluidos los incompletos</summary>'+table(['Consultora','Mes','Par','Estado','N2 imagen','N2 gestión','Motivo'],[[x["cons"],x["mes"],x["panel"],x["estado"],", ".join(map(str,x["img_filas"])),", ".join(map(str,x["ges_filas"])),x["motivo"]] for x in d["PARES"]["auditoria"]])+'</details></section>')
    parts.append('<section id="evol"><h2>4. Evolución y trazabilidad</h2><p>Tablas del alcance de opinión. Cada cifra conserva su fila N2. No se calculan deltas.</p>')
    for g in d["EVOL"]["imagen"]:
        parts.append('<details><summary>'+esc(g["titulo"])+'</summary>'+table(['Serie',*eje],[[f["consultora"],*[str(fmt(f["celdas"][m]["v"]))+" · N2 "+str(f["celdas"][m]["fila"]) if m in f["celdas"] else "—" for m in eje]] for f in g["filas"]])+'</details>')
    parts.append('</section><section id="cross"><h2>5. Cruces · Isasi-Burdman</h2><p>Solo meses con pares admitidos. Gestión agosto 42/48 ratificada visualmente por Claude (p. 3); sin cálculo longitudinal.</p>'+table(['Medida',*eje],[[s["label"],*s["data"]] for s in d["CROSS"].values()])+'</section>')
    parts.append('<section id="revision"><h2>Reservas e impacto</h2><details open><summary>Celdas con reserva ('+str(len(d["reservas"]))+')</summary>'+table(['Serie','Mes','Medida','Valor','N2','Reserva'],[[x["serie"],x["mes"],x["rol"],x["valor"],x["fila"],"; ".join(x["reserva"]) or "Universo/medida no acreditados"] for x in d["reservas"]])+'</details><details><summary>Pendientes de admisión ('+str(len(d["pendientes"]))+')</summary>'+table(['Serie','Mes','N2','Estado','Motivo'],[[x["serie"],x["mes"],x["fila"],x["estado"],x["motivo"]] for x in d["pendientes"]])+'</details><details><summary>Diferencias históricas ('+str(len(d["impacto_historico"]))+')</summary>'+table(['Panel','Consultora','Mes','Campo','Histórico','Candidato','Valoración','Motivo'],[[x["grupo"],x["consultora"],x["mes_anterior"],x["campo"],x["valor_anterior"],x["valor_candidato"],x.get("valor_serie_valoracion"),x["motivo"]] for x in d["impacto_historico"]])+'</details><details><summary>QSocial · balance retrospectivo, separado de QMonitor</summary>'+table(['Indicador','Enero 2026','Noviembre 2026','N2'],[[x["id_indicador"],x["retrospectiva"]["valor_anterior"],x["resultado"],x["fila"]] for x in d["retrospectivas_QSocial"]])+'</details></section>')
    parts.append('<section id="historico"><h2>Histórico de referencia · sin modificar</h2><p>Esta capa reproduce los valores anteriores a P2.4, sin certificar su comparabilidad. Se conserva por separado y no se mezcla con el candidato.</p>')
    for g,ax in [('IMG','MI'),('GESTION','MG')]:
        for f in GROUPS[g]:
            parts.append('<details><summary>'+LABELS[g,f]+' · histórico</summary>'+table(['Consultora',*integral[ax]],[[n,*s[f]] for n,s in integral[g].items()])+'</details>')
    parts.append('<p class="sub">El JSON integral conserva todos los bloques originales, incluidos PARES, EVOL, CROSS y módulos fuera de alcance.</p></section></main></html>')
    return ''.join(parts)

if __name__=="__main__": main()
