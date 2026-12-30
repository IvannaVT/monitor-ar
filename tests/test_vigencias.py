import datetime as dt, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import vigencias as v

RADAR = {'ENCABEZADO': {'publicados': [{'serie': s, 'periodo': 'nov-26'} for s in ('IPC', 'IPCBA_FULL', 'ICC', 'ICG')]},
         'MI': ['Nov-26', 'Dic-26'], 'IMG': {'x': {'pos': [40, None]}}, 'ISN_RD_MES': ['Ago-26', 'Sep-26']}
API = {'fiscal': [['2026-09-01', 1, 1]]}
HTML = 'promulgación sin constatar al 30/12/2026.'

class Vigencias(unittest.TestCase):
    def setUp(self):
        self.l = {x['id']: x for x in v.items(RADAR, API, HTML)}

    def test_plazos_cruzan_el_anio(self):
        self.assertEqual(self.l['ipc']['vence'], '2027-01-18')
        self.assertEqual(self.l['icc']['vence'], '2026-12-28')
        self.assertEqual(self.l['paso']['vence'], '2027-01-06')

    def test_ignora_meses_sin_datos(self):
        self.assertEqual(self.l['imagen']['ultimo'], 'nov-26')

    def test_vence_recien_al_dia_siguiente(self):
        ids = lambda d: {x['id'] for x in v.vencidos(list(self.l.values()), d)}
        self.assertNotIn('ipc', ids(dt.date(2027, 1, 18)))
        self.assertIn('ipc', ids(dt.date(2027, 1, 19)))

    def test_sin_vencidos_no_hay_aviso(self):
        self.assertEqual(v.aviso([]), '')

    def test_falta_la_fecha_de_paso(self):
        with self.assertRaises(SystemExit):
            v.items(RADAR, API, 'sin fecha')

if __name__ == '__main__':
    unittest.main()
