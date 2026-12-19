import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
class Lote19DicTests(unittest.TestCase):
    def test_nuevos_valores_evolucion_trazados(self):
        expected = dict(zip(range(2725, 2736), [35.5,31.5,7.4,4.9,10.3,10.4,41.3,41.5,53.1,38.1,35.8]))
        d = json.loads((ROOT/'data/radar_data.json').read_text())
        cells = {}
        for groups in d['EVOL'].values():
            for group in groups:
                for row in group['filas']:
                    c = row['celdas'].get('Dic-26', {})
                    if c.get('fila') in expected:
                        self.assertEqual(row['evidencia'], 'MEDIA')
                        self.assertTrue(c['secundaria'].startswith('FUENTE SECUNDARIA'))
                        self.assertTrue(c['url_fuente'].startswith('https://'))
                        cells[c['fila']] = c['v']
        self.assertEqual(cells, expected)
        for section in ('Intención de voto','Agenda pública'):
            row = next(r for r in d['COBERTURA'] if r['seccion']==section)
            self.assertIn('Proyección Consultores',row['Dic-26']['fuentes'])
    def test_reservas_fuera_de_generacion(self):
        with (ROOT/'data/radar_trazabilidad.csv').open() as f:
            trace = list(csv.DictReader(f))
        filas = {int(r['fila']) for r in trace if r['base']=='nivel2_indicadores' and r['fila']}
        self.assertFalse(filas & (set(range(2704,2725)) | set(range(2736,2742))))
        for row in trace:
            if row['base']=='nivel2_indicadores' and row['fila'] in {'2453','2454','2459','2460','2461','2462','2463','2464','2465'}:
                self.assertEqual(row['campo'],'2026-11-23→2026-11-27')
