import copy
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from extract_monitor_argy import SERIES, ingest, read_json, digest

NOW="2026-12-15T18:00:00+00:00"
def fixture():
    rows=[]
    for sid,(u,f,g,p) in SERIES.items():
        day={"M":"2026-09-01","Q":"2026-07-01","S":"2026-07-01","D":"2026-12-14"}[f]
        rows.append({"id":sid,"unidad":u,"frecuencia":f,"frescura":"vigente","ultimoValor":12.3,
                     "ultimaFecha":day,"fuente":{"nombre":p,"web":"https://example.org/"},
                     "decimales":1,"descripcion":"Definición sintética "+sid,"nombre":sid,"desestacionalizacion":"no"})
    return {"generado":"2026-12-15T17:00:00+00:00","series":rows}
def raw(d):
    return json.dumps(d).encode()
class TestMonitorArgy(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)
        self.data=fixture()
        self.assertEqual(ingest(raw(self.data),self.path,NOW),13)
        self.state=self.path/"estado.json"
        self.before=self.state.read_bytes()
    def tearDown(self):
        self.tmp.cleanup()
    def fail_unchanged(self, data):
        with self.assertRaises((ValueError,KeyError,TypeError)):
            ingest(raw(data),self.path,NOW)
        self.assertEqual(self.state.read_bytes(),self.before)
        self.assertEqual(len(list((self.path/"originales").glob("*.json"))),1)
    def test_replay(self):
        self.data["generado"]="2026-12-15T17:30:00+00:00"
        self.assertEqual(ingest(raw(self.data),self.path,NOW),0)
        self.assertEqual(self.state.read_bytes(),self.before)
    def test_revision(self):
        self.data["series"][0]["ultimoValor"]=-1.25
        self.assertEqual(ingest(raw(self.data),self.path,NOW),1)
        s=read_json(self.state.read_bytes())
        e=s["eventos"][-1]
        self.assertEqual(e["tipo"],"revision")
        self.assertEqual(e["anterior"]["observacion"]["valor"],12.3)
        self.assertEqual(e["nuevo"]["observacion"]["valor"],-1.25)
        self.assertEqual(len(s["eventos"]),14)
        for item in [e["anterior"],e["nuevo"]]:
            sha=item["evidencia"]["sha256"]
            self.assertEqual(digest((self.path/"originales"/(sha+".json")).read_bytes()),sha)
    def test_new_period(self):
        self.data["series"][0]["ultimaFecha"]="2026-10-01"
        self.assertEqual(ingest(raw(self.data),self.path,NOW),1)
        self.assertEqual(read_json(self.state.read_bytes())["eventos"][-1]["tipo"],"nuevo_periodo")
    def test_backward(self):
        self.data["series"][0]["ultimaFecha"]="2026-08-01"
        self.fail_unchanged(self.data)
    def test_missing(self):
        self.data["series"].pop()
        self.fail_unchanged(self.data)
    def test_duplicate(self):
        self.data["series"].append(copy.deepcopy(self.data["series"][0]))
        self.fail_unchanged(self.data)
    def test_stale(self):
        self.data["series"][0]["frescura"]="demorado"
        self.fail_unchanged(self.data)
    def test_method(self):
        self.data["series"][0]["descripcion"]="Otra definición"
        self.fail_unchanged(self.data)
    def test_invalid(self):
        self.data["series"][0]["ultimoValor"]=float("nan")
        self.fail_unchanged(self.data)
    def test_unit(self):
        self.data["series"][0]["unidad"]="pesos"
        self.fail_unchanged(self.data)
    def test_producer(self):
        self.data["series"][0]["fuente"]["nombre"]="Otro"
        self.fail_unchanged(self.data)
    def test_nonpublic(self):
        s=read_json(self.before)
        self.assertTrue(all(not x["observacion"]["publicable"] for x in s["latest"].values()))
        self.assertTrue(all(x["observacion"]["fecha_publicacion_original"] is None for x in s["latest"].values()))
if __name__=="__main__":
    unittest.main()
