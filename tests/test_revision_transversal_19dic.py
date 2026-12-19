import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class RevisionTransversal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.loads((ROOT/'data/radar_data.json').read_text())

    def test_agenda_es_corte_parcial_trazado(self):
        rows = self.d['AGENDA_RANKING']['items']
        self.assertEqual([(x['fila'], x['valor'], x['mes']) for x in rows],
                         [(2733,53.1,'Dic-26'),(2734,38.1,'Dic-26'),(2735,35.8,'Dic-26')])
        self.assertTrue(all(x['url_fuente'] and x['secundaria'] for x in rows))
        self.assertIn('no constituyen un ranking completo',self.d['AGENDA_RANKING']['nota'])

    def test_capas_separadas_y_ultimo_dato_disponible(self):
        for r in self.d['GAP']:
            if r['grupo']=='Principales problemas':
                self.assertEqual(r['estado'],'nd_sl')
                self.assertIsNone(r['sl'])
                expected = 'Nov-26' if 'desempleo' in r['label'] else 'Dic-26'
                self.assertEqual(r['conv']['mes'],expected)
            self.assertNotIn('brecha',r)
        self.assertEqual(self.d['MI'],self.d['MG'])
        self.assertEqual(len(self.d['MI']),8)

    def test_semaforo_conserva_referencia_y_avance(self):
        for r in self.d['SEMAFORO'][:3]:
            self.assertEqual(r['ultima']['mes'],'Nov-26')
            self.assertEqual(r['avance']['mes'],'Dic-26')
        row=next(r for r in self.d['SEMAFORO'] if r['indicador'].startswith('Balotaje'))
        self.assertEqual(row['ultima']['fila'],2731)
        self.assertIn('41,5%',row['nota'])

    def test_conteo_sl_consistente(self):
        self.assertEqual(len(self.d['SL_INFORMES']),sum(self.d['SL_POR_MES']))
        self.assertEqual(len(self.d['SL_INFORMES']),sum(self.d['SL_CONSULT_VALS']))
