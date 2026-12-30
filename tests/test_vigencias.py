import datetime as dt, json, sys, unittest
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'scripts'))
import vigencias as v

RADAR = {'ENCABEZADO': {'publicados': [{'serie': s, 'periodo': 'nov-26'} for s in ('IPC', 'IPCBA_FULL', 'ICC', 'ICG')]},
         'MI': ['Nov-26', 'Dic-26'], 'IMG': {'x': {'pos': [40, None]}}, 'ISN_RD_MES': ['Ago-26', 'Sep-26']}
API = {'fiscal': [['2026-09-01', 1, 1], ['2026-10-01', None, None]]}
CONFIG = {'fiscal': {'meses_desde_ultimo': 2, 'dia': 25},
          'paso': {'fecha_revision': '2026-12-30', 'estado': 'sin_constatar', 'bo_consultado': False,
                   'texto_publico': 'promulgación, publicación en el Boletín Oficial y cronograma oficial sin constatar'}}

class Vigencias(unittest.TestCase):
    def setUp(self):
        self.l = {x['id']: x for x in v.items(RADAR, API, CONFIG)}

    def test_plazos_cruzan_el_anio(self):
        self.assertEqual(self.l['ipc']['vence'], '2027-01-18')
        self.assertEqual(self.l['icc']['vence'], '2026-12-28')
        self.assertEqual(self.l['paso']['vence'], '2027-01-06')

    def test_ignora_meses_sin_datos(self):
        self.assertEqual(self.l['imagen']['ultimo'], 'nov-26')
        self.assertEqual(self.l['fiscal']['ultimo'], 'sep-26')
        self.assertEqual(self.l['fiscal']['periodo'], '2026-09-01')

    def test_fiscal_plazo_operativo_y_nuevo_periodo(self):
        self.assertEqual(self.l['fiscal']['vence'], '2026-11-25')
        api = {'fiscal': [['2026-09-01', 1, 1], ['2026-11-01', 0, -2]]}
        l = {x['id']: x for x in v.items(RADAR, api, CONFIG)}
        self.assertEqual(l['fiscal']['vence'], '2027-01-25')
        self.assertEqual(l['fiscal']['ultimo'], 'nov-26')

    def test_vence_recien_al_dia_siguiente(self):
        ids = lambda d: {x['id'] for x in v.vencidos(list(self.l.values()), d)}
        self.assertNotIn('ipc', ids(dt.date(2027, 1, 18)))
        self.assertIn('ipc', ids(dt.date(2027, 1, 19)))
        self.assertNotIn('fiscal', ids(dt.date(2026, 11, 25)))
        self.assertIn('fiscal', ids(dt.date(2026, 11, 26)))

    def test_sin_vencidos_no_hay_aviso(self):
        self.assertEqual(v.aviso([]), '')

    def test_configuracion_del_repositorio(self):
        config = json.loads((RAIZ / 'data/vigencias_config.json').read_text(encoding='utf-8'))
        self.assertTrue(1 <= config['fiscal']['dia'] <= 28)
        self.assertIsInstance(config['paso']['bo_consultado'], bool)
        self.assertTrue(config['paso']['texto_publico'])
        self.assertEqual(len(v.items(RADAR, API, config)), 8)

    def test_paso_config_independiente_del_html(self):
        self.assertIn('revisión 30/12/2026', self.l['paso']['ultimo'])
        self.assertIn('sin constatación oficial', self.l['paso']['ultimo'])
        self.assertIn('BO no consultado', self.l['paso']['ultimo'])
        self.assertIn('sin constatar al 30/12/2026', self.l['paso']['texto_publico'])
        self.assertNotIn('verificado', self.l['paso']['ultimo'])

if __name__ == '__main__':
    unittest.main()
