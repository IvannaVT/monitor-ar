import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import opinion_p2 as p
import opinion_p2_integral as i

class Integral(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base=json.loads((ROOT/"data/radar_data.json").read_text())
        cls.strict=p.generar(p.cargar_captura(),cls.base)
        cls.result=i.adaptar(cls.base,cls.strict)
        cls.v=cls.result[i.KEY]
    def test_historico_y_modulos_intactos(self):
        self.assertEqual({k:v for k,v in self.result.items() if k!=i.KEY},self.base)
        self.assertEqual(self.v["control"]["historial_sha256"],i.digest(self.base))
    def test_ejes_y_trazabilidad(self):
        self.assertEqual(self.v["MI"],self.v["MG"])
        self.assertEqual(self.v["MI"][-1],"Dic-26")
        self.assertEqual(len(self.v["trazabilidad"]),self.strict["control"]["celdas_sin_reserva"])
        for g,fs in i.GROUPS.items():
            for s in self.v[g].values():
                self.assertTrue(s["color"])
                for f in fs:self.assertEqual(len(s[f]),len(self.v["MI"]))
        self.assertEqual(sum(f["n"] for g in self.v["EVOL"]["imagen"] for f in g["filas"]),len(self.v["trazabilidad"]))
        self.assertTrue(all(f["delta"] is None for g in self.v["EVOL"]["imagen"] for f in g["filas"]))
    def test_pares_y_cross(self):
        p=self.v["PARES"];self.assertEqual(len(p["pares"]),self.strict["control"]["pares_sin_reserva"])
        self.assertEqual(p["cambios"],[])
        self.assertEqual(sum(x["olas_pareadas"] for x in p["resumen"].values()),len(p["pares"]))
        self.assertEqual(len(p["auditoria"]),self.strict["control"]["pares_evaluados"])
        for x in p["pares"]:
            self.assertEqual(round(x["gestion"]-x["imagen"],6),x["gap"])
            self.assertEqual(x["campo_ini"],"")
        for k,l in (("imgPos","gestAprob"),("imgNeg","gestDesaprob")):
            for a,b in zip(self.v["CROSS"][k]["data"],self.v["CROSS"][l]["data"]):self.assertEqual(a is None,b is None)
    def test_identidades_selectivas_y_reservas(self):
        rows={x["fila"]:x for x in self.strict["auditoria"]}
        for f in (2512,2514,492,497,2516,2519,1182,1217,1803,1948,1950):
            self.assertTrue(rows[f]["id_ola"])
        for f in (516,1804,1949,1183,2504,2505,1092):
            self.assertTrue(rows[f]["reserva"])
            self.assertNotEqual(rows[f]["estado_p2"],"candidato_sin_reserva")
        self.assertTrue(rows[2208]["reserva"])
        self.assertEqual(rows[2208]["estado_p2"],"candidato_con_reserva")
        self.assertEqual(self.v["GESTION"]["Isasi"]["aprob"][self.v["MG"].index("Ago-26")],42)
        self.assertEqual(self.v["GESTION"]["Isasi"]["desaprob"][self.v["MG"].index("Ago-26")],48)
        pares=[x for x in self.v["PARES"]["pares"] if x["cons"]=="Isasi" and x["mes"]=="Ago-26"]
        self.assertEqual({(x["panel"],x["imagen"],x["gestion"],x["gap"]) for x in pares},{("fav",38,42,4),("des",46,48,2)})
        for f in (2375,2376,2526,2527,2528,2529):self.assertEqual(rows[f]["estado_p2"],"pendiente_identidad")
        self.assertEqual(rows[1803]["fila_n1"],404)
        self.assertEqual(rows[1950]["fila_n1"],405)
        for f in (2612,2613,2614):self.assertEqual(rows[f]["estado_p2"],"retrospectiva_con_reserva")
    def test_preview_determinista(self):
        self.assertEqual(self.result,i.adaptar(self.base,self.strict))
        h=i.render(self.result)
        self.assertEqual(h,i.render(self.result))
        for token in ("NO PUBLICABLE",'id="img"','id="gestion"','id="pares"','id="evol"','id="cross"','id="historico"'):
            self.assertIn(token,h)
        self.assertNotIn("https://drive.google.com/file/d/",h)
if __name__=="__main__": unittest.main()
