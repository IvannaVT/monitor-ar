import unittest
from monitor_argy_historia import trend,contiguous,period_label,spark

def points(a,b,x,y):
    return [{"fecha":a,"valor":x},{"fecha":b,"valor":y}]
class TestTendencias(unittest.TestCase):
    def test_activity(self):
        t=trend("emae_interanual",points("2026-08-01","2026-09-01",-1.6,-1.2))
        self.assertEqual((t["flecha"],t["color"],t["delta_pp"]),("↑","favorable","0.4"))
    def test_poverty(self):
        self.assertEqual(trend("pobreza_personas",points("2025-07-01","2026-01-01",35,32))["color"],"favorable")
    def test_credit(self):
        self.assertEqual(trend("credito_familias_real_interanual",points("2026-08-01","2026-09-01",2,3))["color"],"neutro")
    def test_flat(self):
        self.assertEqual(trend("mora_familias",points("2026-08-01","2026-09-01",2,2))["flecha"],"→")
    def test_gap(self):
        self.assertIsNone(trend("emae_interanual",points("2026-07-01","2026-09-01",1,2))["delta_pp"])
    def test_no_data(self):
        self.assertEqual(trend("pbi_interanual",[])["flecha"],"—")
    def test_nowcast(self):
        self.assertTrue(contiguous("pobreza_nowcast","2026-04-01","2026-05-01"))
        self.assertEqual(period_label("pobreza_nowcast","2026-11-01"),"nov 2026 – abr 2027")
    def test_quarter(self):
        self.assertTrue(contiguous("pbi_interanual","2026-01-01","2026-04-01"))
    def test_daily(self):
        self.assertTrue(contiguous("tasa_personales","2026-12-10","2026-12-11"))
        self.assertFalse(contiguous("tasa_personales","2026-11-01","2026-12-11"))
    def test_spark_gap(self):
        self.assertNotIn("<line ",spark("emae_interanual",[{"fecha":"2026-01-01","valor":1},{"fecha":"2026-03-01","valor":2},{"fecha":"2026-05-01","valor":3}]))
if __name__=="__main__":
    unittest.main()
