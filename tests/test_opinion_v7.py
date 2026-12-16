import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from opinion_v7 import evaluate

def obs(n, **kw):
    return dict(dict(fila=n,serie="A",rol="img_pos",resultado="40",unidad="%",anio="2026",mes_nominal=n,id_ola=str(n),orden_ola=n,evidencia_orden="ficha",evidencia_mes_nominal="portada",evidencia_identidad="ficha",universo="adultos",universo_acreditado=True,universo_id="adultos",pregunta_id="p",denominador_id="total",metodologia_id="m",instrumento_id="i",evidencia_equivalencia="ficha"),**kw)

class V7(unittest.TestCase):
    def admitted(self,xs): return [x["fila"] for x in evaluate(xs)["auditoria"] if x["admisible"]]
    def test_three(self): self.assertEqual(self.admitted([obs(i) for i in (1,2,3)]),[1,2,3])
    def test_two(self): self.assertEqual(self.admitted([obs(1),obs(2)]),[])
    def test_gap(self): self.assertEqual(self.admitted([obs(i) for i in (1,3,4)]),[])
    def test_instrument(self): self.assertEqual(self.admitted([obs(1),obs(2,instrumento_id="other"),obs(3)]),[])
    def test_duplicate(self): self.assertEqual(self.admitted([obs(1),obs(2,fila=2377),obs(3)]),[])
    def test_temporal(self): self.assertEqual(self.admitted([obs(1),obs(2,fila=142),obs(3)]),[])
    def test_universe(self): self.assertEqual(self.admitted([obs(1),obs(2,universo=""),obs(3)]),[])
    def test_missing_evidence(self): self.assertEqual(self.admitted([obs(1),obs(2,evidencia_mes_nominal=None),obs(3)]),[])
    def test_reserve(self): self.assertEqual(self.admitted([obs(1),obs(2,reserva=["pending"]),obs(3)]),[])
    def test_collision(self): self.assertEqual(self.admitted([obs(1),obs(2),obs(3),obs(4,mes_nominal=2)]),[])
    def test_pulso(self):
        x=evaluate([obs(1,fila=2541,serie="Pulso Research",resultado="36.4",reserva=["Redacción literal de pregunta no acreditada"])])["auditoria"][0]
        self.assertFalse(x["admisible"]); self.assertTrue(x["notas_v7"])
    def test_pair(self):
        a=[obs(i) for i in (1,2,3)]; b=[obs(i,fila=i+10,rol="gest_aprob",pregunta_id="g") for i in (1,2,3)]
        self.assertEqual(len(evaluate(a+b)["pares"]),3)
    def test_pair_universe(self):
        a=[obs(i) for i in (1,2,3)]; b=[obs(i,fila=i+10,rol="gest_aprob",universo_id="other") for i in (1,2,3)]
        self.assertEqual(evaluate(a+b)["pares"],[])
    def test_retrospective(self): self.assertEqual(self.admitted([obs(1),obs(2,retrospectiva=True),obs(3)]),[])
    def test_backwards_month(self): self.assertEqual(self.admitted([obs(1,mes_nominal=3),obs(2,mes_nominal=2),obs(3,mes_nominal=1)]),[])
    def test_one(self): self.assertEqual(self.admitted([obs(1)]),[])

class Normalization(unittest.TestCase):
    def test_no_inference(self):
        from normalizar_opinion_v7 import normalize
        x={"fila":1,"resultado":"40","mes_nominal":"1","anio":"2026"}
        self.assertEqual(normalize({"observaciones":[x]},{}),[x])
    def test_no_value_override(self):
        from normalizar_opinion_v7 import normalize
        with self.assertRaises(ValueError): normalize({"observaciones":[{"fila":1}]},{"1":{"resultado":"99"}})

if __name__=="__main__": unittest.main()
