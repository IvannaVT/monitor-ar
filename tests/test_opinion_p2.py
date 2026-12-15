import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import opinion_p2 as p
BASE={"MI":["Nov-26"],"MG":["Nov-26"],"IMG":{},"GESTION":{}}

def obs(f,rol="img_pos",**kw):
    x={"fila":f,"serie":"Serie A","rol":rol,"resultado":"40.4","unidad":"%",
        "categoria":"Positiva" if (rol or "").startswith("img") else "Aprueba",
        "pregunta":"Imagen de Milei" if (rol or "").startswith("img") else "Aprueba la gestión nacional",
        "universo":"Mayores de 18 años en Argentina","universo_acreditado":True,
        "publicacion_original":"2026-12","evidencia_publicacion":"Fuente acreditada",
        "fila_n1":10,"id_ola":"ola A","medida":"imagen_personal" if (rol or "").startswith("img") else "aprobacion_gestion",
        "estado_origen":"recuperado","duplicado_de":None,"reserva":[]}
    x.update(kw);return x
def run(*xs):
    return p.generar({"version":1,"corte":"2026-12-15","observaciones":list(xs),"lote":{}},BASE)

class P2(unittest.TestCase):
    def test_publicacion_no_nominal_ni_campo(self):
        self.assertEqual(p.mes_publicacion("2026-12"),"Dic-26")
        self.assertEqual(p.mes_publicacion("2025-12-31"),"Dic-25")
        self.assertIsNone(p.mes_publicacion("2026-02-30"))
        d=run(obs(1,publicacion_original=None,mes_nominal="12",campo_inicio="2026-12-01"))
        self.assertEqual(d["auditoria"][0]["estado_p2"],"pendiente_publicacion")
        self.assertFalse(d["celdas_candidatas"])
    def test_universo_no_informado(self):
        a=obs(1,universo="No informado",universo_acreditado=False)
        b=obs(2,"gest_aprob",universo="No informado",universo_acreditado=False)
        d=run(a,b)
        self.assertFalse(d["PARES"]["pares"])
        self.assertFalse(d["IMG"])
    def test_par_solo_misma_ola(self):
        self.assertFalse(run(obs(1),obs(2,"gest_aprob",id_ola="otra"))["PARES"]["pares"])
        self.assertFalse(run(obs(1),obs(2,"gest_aprob",universo="Mayores de 16 años"))["PARES"]["pares"])
        d=run(obs(1),obs(2,"gest_aprob",resultado="36.2"))
        self.assertEqual(d["PARES"]["pares"][0]["gap"],-4.2)
        self.assertEqual(d["PARES"]["pares"][0]["mes"],"Dic-26")
        self.assertFalse(d["PARES"]["cambios"])
    def test_no_equivaler_valoracion_aprobacion(self):
        self.assertFalse(run(obs(1),obs(2,"gest_aprob",medida="valoracion_gestion"))["PARES"]["pares"])
    def test_colision_aun_si_valor_igual(self):
        d=run(obs(1),obs(2,id_ola="otra"))
        self.assertEqual(len(d["colisiones"]),1)
        self.assertFalse(d["celdas_candidatas"])
    def test_duplicado_confirmado_excluido(self):
        d=run(obs(1),obs(2,duplicado_de=1,estado_origen="duplicado_confirmado"))
        self.assertEqual(d["celdas_candidatas"][0]["fila"],1)
        self.assertEqual(d["auditoria"][1]["estado_p2"],"excluido_duplicado")
    def test_reserva_no_publicable(self):
        d=run(obs(1,reserva=["Pregunta literal no acreditada"]))
        self.assertEqual(d["celdas_candidatas"][0]["estado"],"candidato_con_reserva")
        self.assertFalse(d["IMG"])
    def test_qsocial_separado(self):
        d=run(obs(1,serie="QSocial",rol=None,retrospectiva={"periodo_actual":"2026-11","periodo_anterior":"2026-01","valor_anterior":"45"}),obs(2,serie="QMonitor"))
        self.assertEqual(len(d["retrospectivas_QSocial"]),1)
        self.assertEqual(list(d["IMG"]),["QMonitor"])
    def test_valoraciones_en_series_separadas(self):
        d=run(obs(1,"gest_aprob"),obs(2,"gest_aprob",medida="valoracion_gestion",publicacion_original="2026-11",id_ola="previa"))
        self.assertEqual(set(d["GESTION"]),{"Serie A","Serie A · valoración"})
    def test_equivalencia_especifica(self):
        a=obs(1,equivalencia_par_acreditada="confirmada",evidencia_equivalencia_par="reporte")
        b=obs(2,"gest_aprob",medida="valoracion_gestion",equivalencia_par_acreditada="confirmada",evidencia_equivalencia_par="reporte")
        self.assertEqual(len(run(a,b)["PARES"]["pares"]),1)
        self.assertFalse(run(a,dict(b,equivalencia_par_acreditada="otra"))["PARES"]["pares"])
    def test_captura_real(self):
        s=json.loads(p.SOURCE.read_text());a=json.loads((ROOT/"data/radar_data.json").read_text());d=p.generar(s,a)
        self.assertEqual(sorted(s["lote"].values()),[3,6,10,62])
        rows={x["fila"]:x for x in d["auditoria"]}
        for f,v in {2534:"34",2535:"52",2536:"41",2537:"55",2539:"35.7",2540:"61.4",2541:"36.4",2542:"61"}.items():
            self.assertEqual(rows[f]["resultado"],v)
            self.assertEqual(rows[f]["publicacion_original"],"2026-12")
        for f in [1230,1234,2377]: self.assertEqual(rows[f]["estado_p2"],"excluido_duplicado")
        for f in [2612,2613,2614]: self.assertEqual(rows[f]["estado_p2"],"retrospectiva_con_reserva")
        self.assertFalse(any(x["serie"]=="Equipo Mide" and x["mes"]=="Dic-26" for x in d["PARES"]["pares"]))
        self.assertEqual(rows[2457]["publicacion_original"],"2026-11-13")
        self.assertEqual(rows[2457]["fila_n1_fuente"],392)
        self.assertEqual(rows[2453]["publicacion_original"],"2026-12-02")
        self.assertTrue(all(rows[f]["estado_p2"]=="candidato_con_reserva" for f in (2453,2454,2459,2460)))
        self.assertEqual(d,p.generar(s,a))
if __name__=="__main__":unittest.main()
