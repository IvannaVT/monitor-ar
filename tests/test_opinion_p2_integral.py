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
        for f in (516,1949,1183,2504,2505,1092):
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
    def test_vinculos_retrospectivos_acotados(self):
        rows={x["fila"]:x for x in self.strict["auditoria"]}
        for n1,orig,fs in ((285,331,(1545,1583,2281,2282)),(46,331,(1546,)),(96,331,(1547,1585)),(293,349,(1603,1604,2271,2272))):
            for f in fs:
                self.assertEqual(rows[f]["fila_n1"],n1)
                self.assertEqual(rows[f]["fila_n1_anterior"],orig)
                self.assertIn(rows[f]["estado_p2"],("candidato_sin_reserva","candidato_con_reserva"))
        for f in (1546,):
            self.assertEqual(rows[f]["estado_p2"],"candidato_con_reserva")
        self.assertEqual(rows[1546]["resultado"],"56.1")
        for f in (1545,1546,1583,2281,2282):
            self.assertIsNone(rows[f]["campo_inicio"])
            self.assertNotIn("Campo no acreditado",rows[f]["reserva"])
            self.assertEqual(rows[f]["reservas_cerradas_por_vinculo"],["Campo no acreditado"])
        for f in (*range(1559,1564),1584,1548,1549,1586,1587,*range(1605,1613),*range(2273,2281),*range(2283,2291)):
            self.assertEqual(rows[f]["estado_p2"],"pendiente_identidad")
        pares=[x for x in self.v["PARES"]["pares"] if x["cons"] in ("Zentrix","QMonitor") and x["mes"]=="May-26"]
        self.assertEqual({(x["cons"],x["panel"]) for x in pares},{("Zentrix","fav"),("Zentrix","des"),("QMonitor","fav"),("QMonitor","des")})
    def test_revision_visual_ivanna(self):
        rows={x["fila"]:x for x in self.strict["auditoria"]}
        for f in (1804,1604):
            self.assertEqual(rows[f]["estado_p2"],"candidato_sin_reserva")
            self.assertTrue(rows[f]["evidencia_visual_ivanna"])
        for f in (1949,1183,1092,1093,1094,1095,2534,2535,2536,2537,2541,2542,2453,2454,2459,2460):
            self.assertEqual(rows[f]["estado_p2"],"candidato_con_reserva")
        for f in (2453,2454):
            self.assertEqual(rows[f]["pregunta"],"¿Apruebas o desapruebas el desempeño del presidente Javier Milei?")
            self.assertNotIn("Pregunta literal no informada",rows[f]["reserva"])
            self.assertIsNone(rows[f]["campo_inicio"])
        self.assertEqual(rows[1949]["resultado"],"59.6")
        self.assertEqual(rows[470]["estado_p2"],"pendiente_identidad")
        self.assertFalse(rows[2534]["universo_acreditado"])
    def test_segunda_revision_visual(self):
        rows={x["fila"]:x for x in self.strict["auditoria"]}
        for f in (693,694,713):
            self.assertEqual(rows[f]["fila_n1"],214)
            self.assertEqual(rows[f]["id_ola"],"OPSA_MSP|2026-09|N1:214")
            self.assertEqual(rows[f]["estado_p2"],"candidato_con_reserva")
            self.assertIn("3031",rows[f]["evidencia_visual_ivanna"])
        self.assertEqual(rows[470]["estado_p2"],"pendiente_identidad")
        self.assertIn("965",rows[470]["evidencia_visual_ivanna"])
        for f in (2453,2454,2459,2460):
            self.assertEqual(rows[f]["estado_p2"],"candidato_con_reserva")
            self.assertIsNone(rows[f]["campo_inicio"])
            self.assertIn("25–29/11",rows[f]["evidencia_visual_ivanna"])
        self.assertEqual(rows[1183]["estado_p2"],"candidato_con_reserva")
        self.assertIn("2025",rows[1183]["evidencia_visual_ivanna"])
    def test_lote_a1(self):
        rows={x["fila"]:x for x in self.strict["auditoria"]}
        grupos={20:(116,117),37:(236,237,250,251),94:(258,259,272,273),457:(2255,2256,2257,2258),147:(223,317),49:(340,341),39:(280,281),24:(180,),333:(1557,)}
        for n1,fs in grupos.items():
            for f in fs:
                self.assertEqual(rows[f]["fila_n1"],n1)
                self.assertTrue(rows[f]["id_ola"])
                self.assertEqual(rows[f]["estado_p2"],"candidato_con_reserva" if f in (340,341) else "candidato_sin_reserva")
        self.assertEqual(rows[1557]["id_ola"],rows[1247]["id_ola"])
        self.assertIn("Campo no acreditado",rows[1557]["reservas_cerradas_por_vinculo"])
        self.assertEqual(rows[223]["serie"],"Management & Fit (para CEIL-CONICET)")
        pares=[x for x in self.v["PARES"]["pares"] if (x["cons"]=="RDT" and x["mes"] in ("Jun-26","Jul-26")) or (x["cons"]=="AtlasIntel" and x["mes"]=="May-26")]
        self.assertEqual(len(pares),6)
        self.assertEqual({(x["cons"],x["mes"],x["panel"],x["gap"]) for x in pares},{("RDT","Jun-26","fav",-7.3),("RDT","Jun-26","des",2.1),("RDT","Jul-26","fav",-6.7),("RDT","Jul-26","des",1.3),("AtlasIntel","May-26","fav",1.9),("AtlasIntel","May-26","des",-2.7)})
    def test_lote_a2_sin_duplicar_ni_levantar_reservas(self):
        rows={x["fila"]:x for x in self.strict["auditoria"]}
        grupos={21:(142,143),93:(1556,1578),173:(383,1579),98:(2498,2499),214:(693,694,713)}
        for n1,fs in grupos.items():
            for f in fs:
                self.assertEqual(rows[f]["fila_n1"],n1)
                self.assertTrue(rows[f]["id_ola"])
                self.assertEqual(rows[f]["estado_p2"],"candidato_con_reserva")
                self.assertTrue(rows[f]["reserva"])
        for f in (2498,2499):
            self.assertTrue(any("quienes conocen" in r for r in rows[f]["reserva"]))
        self.assertEqual(rows[470]["estado_p2"],"pendiente_identidad")
        self.assertIn("965",rows[470]["evidencia_visual_ivanna"])
        self.assertEqual(rows[965]["estado_p2"],"candidato_sin_reserva")
        self.assertEqual(len({x["fila"] for x in self.strict["auditoria"]}),self.strict["control"]["observaciones"])
    def test_preview_determinista(self):
        self.assertEqual(self.result,i.adaptar(self.base,self.strict))
        h=i.render(self.result)
        self.assertEqual(h,i.render(self.result))
        for token in ("NO PUBLICABLE",'id="img"','id="gestion"','id="pares"','id="evol"','id="cross"','id="historico"'):
            self.assertIn(token,h)
        self.assertNotIn("https://drive.google.com/file/d/",h)
if __name__=="__main__": unittest.main()
