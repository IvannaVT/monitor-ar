import sys, unittest
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import revisar_encuestas_secundarias as r

D = date
BASE = {
    ("SYNOPSIS_2026_10_NAC", "Nacional"): {
        "tipos": {"primera", "balotaje"},
        "campos": {(D(2026, 9, 8), D(2026, 9, 15)), (D(2026, 10, 12), D(2026, 10, 17))},
        "olas": {("primera", D(2026, 9, 8), D(2026, 9, 15)),
                 ("balotaje", D(2026, 10, 12), D(2026, 10, 17))}},
    ("GFEEDBACK_2026_10_CORDOBA", "Córdoba"): {
        "tipos": set(), "campos": {(D(2026, 10, 13), D(2026, 10, 16))}, "olas": set()},
}


def enc(consultora, tipo, a, z, ambito="Nacional", pub="", valores="A 60; B 40"):
    return dict(ambito=ambito, consultora=consultora, tipo=tipo, campo_inicio=a, campo_fin=z,
                publicacion=pub, muestra="", margen="", tecnica="", valores=valores, url="")


class T(unittest.TestCase):
    def estado(self, *a, **k):
        return r.comparar(enc(*a, **k), BASE)[0]

    def test_misma_ola(self):
        self.assertEqual(self.estado("Synopsis", "balotaje", "2026-10-12", "2026-10-17"), "EN BASE")

    def test_dos_olas_en_un_informe(self):
        self.assertEqual(self.estado("Synopsis", "espacio", "2026-10-12", "2026-10-17"), "REVISAR")

    def test_informe_sin_voto(self):
        self.assertEqual(self.estado("Grupo Feedback", "presidente", "2026-10-13", "2026-10-16",
                                     ambito="Córdoba"), "FALTA EL VOTO")

    def test_nacional_no_cubre_provincia(self):
        self.assertEqual(self.estado("Synopsis", "balotaje", "2026-10-12", "2026-10-17",
                                     ambito="Tucumán"), "NUEVA")

    def test_sin_fechas_no_se_infieren(self):
        self.assertEqual(self.estado("Synopsis", "espacio", "", "", pub="2026-12-27"), "REVISAR")

    def test_alias_y_ambitos(self):
        self.assertEqual(r.clave("ESPOP (UdeSA)"), "UDESAESPOP")
        self.assertEqual(r.ambito_base("Otra provincia (Cordoba)"), "Córdoba")
        self.assertIsNone(r.ambito_base("Municipio (Córdoba Capital)"))

    def test_faltantes(self):
        f = r.faltantes(enc("X", "espacio", "", "", valores="A 37; B 35,5"))
        self.assertIn("fechas de campo", f)
        self.assertIn("valores suman 72,5", f)

    def test_base_real(self):
        self.assertIn(("ZUBANCORDOBA_2026_10_NAC", "Nacional"), r.leer_base())


if __name__ == "__main__":
    unittest.main()
