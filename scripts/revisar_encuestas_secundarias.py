#!/usr/bin/env python3
"""Compara encuestas relevadas en encuestas-argentinas.com con los extractos N1/N2.

Solo detecta y propone: no escribe en data/, no carga observaciones ni publica.

  python scripts/revisar_encuestas_secundarias.py captura.txt \
      [--registro vistas.json] [--guardar] [--salida lista.json]

La captura tiene una encuesta por linea, con 11 campos separados por «|»
(vacio = la pagina no lo informa; fechas AAAA-MM-DD):
  ambito|consultora|tipo|campo_inicio|campo_fin|publicacion|muestra|margen|tecnica|valores|url
tipo: gobernador, presidente, espacio o balotaje. ambito: Nacional o provincia.
valores: «Nombre 12,3; Otro 4,5». --registro evita repetir encuestas ya listadas.
"""
import argparse, csv, glob, json, re, sys, unicodedata
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CAMPOS = ("ambito consultora tipo campo_inicio campo_fin publicacion muestra margen "
          "tecnica valores url").split()
TIPOS = {"gobernador", "presidente", "espacio", "balotaje"}
AMBITOS = {"Nacional", "Córdoba", "Tucumán", "Entre Ríos", "Catamarca"}
# Texto de la pagina -> prefijo de id_informe en N2
ALIAS = [("espop", "UDESAESPOP"), ("psicologiasocialaplicada", "OPSA"),
         ("haime", "HAIME"), ("feedback", "GFEEDBACK"), ("proyeccion", "PROYECCION"),
         ("rdt", "RDT"), ("maya", "MAYA"), ("gvozdenovich", "GVOZDENOVICH")]


def plano(t):
    t = unicodedata.normalize("NFD", t or "")
    return "".join(c for c in t if unicodedata.category(c) != "Mn").lower()


def clave(consultora):
    p = re.sub(r"[^a-z0-9]", "", plano(consultora))
    return next((v for k, v in ALIAS if k in p), p.upper())


def fecha(t):
    t = (t or "").strip()
    m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", t)
    if m:
        t = "-".join(reversed(m.groups()))
    try:
        return date.fromisoformat(t)
    except ValueError:
        return None


def ambito_base(j):
    p = plano(j)
    if "capital" in p or "municip" in p or "ciudad" in p:
        return None
    if p.startswith("nacional"):
        return "Nacional"
    return next((a for a in AMBITOS if a != "Nacional" and plano(a) in p), None)


def tipo_base(ind):
    if "BALOT" in ind or "BALLOT" in ind:
        return "balotaje"
    if "VOTO" not in ind:
        return None
    return "gobernador" if "GOB" in ind else "primera"


def leer_base(raiz=RAIZ):
    """{(id_informe, ambito): {'tipos': set, 'campos': set, 'olas': {(tipo, inicio, fin)}}}

    Un id_informe puede reunir mas de una ola (p. ej. SYNOPSIS_2026_10_NAC), por
    eso el campo se guarda tambien por tipo de voto y no solo por informe."""
    b = Path(raiz) / "data/bases"
    base = defaultdict(lambda: {"tipos": set(), "campos": set(), "olas": set()})
    fechas = defaultdict(set)
    filas = []
    for f in sorted(glob.glob(str(b / "*.tsv"))):
        with open(f, encoding="utf-8-sig", newline="") as h:
            filas += list(csv.DictReader(h, delimiter="\t"))
    for f in sorted(glob.glob(str(b / "provincias*.json"))):
        filas += json.loads(Path(f).read_text(encoding="utf-8"))["n2"]
    jur = {r["id_registro"]: r["jurisdiccion"] for r in filas
           if r.get("id_registro") and r.get("jurisdiccion")}
    for r in filas:
        i = r.get("id_informe")
        if not i:
            continue
        a = fecha(r.get("fecha_campo_inicio") or r.get("campo_ini"))
        z = fecha(r.get("fecha_campo_fin") or r.get("campo_fin"))
        if not a and "→" in (r.get("campo") or ""):
            a, z = map(fecha, r["campo"].split("→", 1))
        if a and z:
            fechas[i].add((a, z))
        j = r.get("jurisdiccion") or jur.get(r.get("id_registro"))
        amb = ambito_base(j)
        if amb is None and not j and i.endswith("_NAC"):
            amb = "Nacional"
        if amb:
            t = tipo_base(r.get("id_indicador") or "")
            base[(i, amb)]["tipos"] |= {t} if t else set()
            if t and a and z:
                base[(i, amb)]["olas"].add((t, a, z))
    for (i, _), v in base.items():
        v["campos"] = fechas[i]
    return base


def leer_captura(ruta):
    out, vistos = [], set()
    for n, l in enumerate(Path(ruta).read_text(encoding="utf-8").splitlines(), 1):
        if not l.strip() or l.startswith("#"):
            continue
        p = [x.strip() for x in l.split("|")]
        if len(p) != len(CAMPOS):
            sys.exit(f"Línea {n}: {len(p)} campos, se esperaban {len(CAMPOS)}")
        e = dict(zip(CAMPOS, p))
        if e["ambito"] not in AMBITOS or e["tipo"] not in TIPOS:
            sys.exit(f"Línea {n}: ámbito o tipo desconocido ({e['ambito']}, {e['tipo']})")
        for k in ("campo_inicio", "campo_fin", "publicacion"):
            if e[k] and not fecha(e[k]):
                sys.exit(f"Línea {n}: {k} inválido: {e[k]}")
        if not e["url"].startswith("https://"):
            sys.exit(f"Línea {n}: falta el enlace a la fuente")
        if e["url"] in vistos:
            sys.exit(f"Línea {n}: enlace repetido en la captura: {e['url']}")
        vistos.add(e["url"])
        out.append(e)
    return out


def comparar(e, base):
    k, t = clave(e["consultora"]), e["tipo"]
    t = "primera" if t in ("presidente", "espacio") else t
    a, z = fecha(e["campo_inicio"]), fecha(e["campo_fin"])
    inf = [(i, v) for (i, amb), v in base.items() if amb == e["ambito"] and i.startswith(k)]
    if a and z:
        tol = timedelta(days=1)
        misma = [(i, v) for i, v in inf
                 if any(abs(a - x) <= tol and abs(z - y) <= tol for x, y in v["campos"])]
        con = [i for i, v in inf if any(
            t == u and abs(a - x) <= tol and abs(z - y) <= tol for u, x, y in v["olas"])]
        if con:
            return "EN BASE", con
        # el informe tiene ese tipo de voto, pero no consta que sea de esta ola
        sin_ola = [i for i, v in misma if t in v["tipos"]]
        if sin_ola:
            return "REVISAR", sin_ola
        if misma:
            return "FALTA EL VOTO", [i for i, _ in misma]
        # informes de la misma consultora sin fechas, o con campo que se superpone
        dudosos = [i for i, v in inf if
                   (not v["campos"] and re.search(rf"_{z.year}_{z.month:02d}_", i)) or
                   any(x <= z and a <= y for x, y in v["campos"])]
        return ("REVISAR", dudosos) if dudosos else ("NUEVA", [])
    ref = fecha(e["publicacion"])
    meses = {(ref.year, ref.month), ((ref - timedelta(days=ref.day)).year,
                                    (ref - timedelta(days=ref.day)).month)} if ref else set()
    return "REVISAR", [i for i, _ in inf if any(f"_{y}_{m:02d}_" in i for y, m in meses)]


def faltantes(e):
    f = [n for k, n in (("campo_inicio", "fechas de campo"), ("muestra", "muestra"),
                        ("margen", "margen de error"), ("tecnica", "técnica")) if not e[k]]
    nums = [float(x.replace(",", ".")) for x in re.findall(r"(\d+(?:,\d+)?)\s*(?:;|$)", e["valores"])]
    if nums and abs(sum(nums) - 100) > 1.5:
        f.append(f"valores suman {sum(nums):.1f}".replace(".", ","))
    return f


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("captura")
    ap.add_argument("--registro")
    ap.add_argument("--guardar", action="store_true")
    ap.add_argument("--salida")
    o = ap.parse_args(argv)
    reg = {}
    if o.registro and Path(o.registro).exists():
        reg = json.loads(Path(o.registro).read_text(encoding="utf-8"))
    base, lista = leer_base(), []
    for e in leer_captura(o.captura):
        estado, ids = comparar(e, base)
        antes = reg.get(e["url"])
        novedad = "nueva" if antes is None else (
            "cambió" if any(antes.get(k) != e[k] for k in CAMPOS) else "ya listada")
        lista.append({**e, "estado": estado, "informes_base": sorted(set(ids)),
                      "faltantes": faltantes(e), "novedad": novedad})
        reg[e["url"]] = {**e, "decision": (antes or {}).get("decision", "pendiente"),
                         "primera_vez": (antes or {}).get("primera_vez", date.today().isoformat())}
    if o.salida:
        Path(o.salida).write_text(json.dumps(lista, ensure_ascii=False, indent=1), encoding="utf-8")
    if o.guardar and o.registro:
        Path(o.registro).write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding="utf-8")
    for x in lista:
        if x["novedad"] != "ya listada":
            print(" | ".join([x["estado"], x["novedad"], x["ambito"], x["consultora"], x["tipo"],
                              f"{x['campo_inicio']}→{x['campo_fin']}", ",".join(x["informes_base"]) or "-",
                              "; ".join(x["faltantes"]) or "-"]))
    print(f"{len(lista)} leídas, {sum(x['novedad'] == 'ya listada' for x in lista)} ya listadas")


if __name__ == "__main__":
    main()
