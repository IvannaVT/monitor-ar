import json,csv,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Cierre19DicImagen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=json.loads((ROOT/'data/radar_data.json').read_text())
    def test_ventana_y_series(self):
        d=self.d
        self.assertEqual(d['MI'],['May-26','Jun-26','Jul-26','Ago-26','Sep-26','Oct-26','Nov-26','Dic-26'])
        self.assertEqual(d['MG'],d['MI'])
        self.assertEqual(d['IMG']['Isasi']['pos'][:5],[42,42,43,38,38])
        self.assertEqual(d['IMG']['Isasi']['neg'][:5],[43,44,44,46,46])
        self.assertEqual(d['GESTION']['Isasi']['aprob'][:5],[46,45,46,42,43])
        self.assertEqual(d['GESTION']['Isasi']['desaprob'][:5],[45,48,47,48,49])
        self.assertEqual(d['GESTION']['Pulso Research']['desaprob'][-3:],[66.4,59.6,61.4])
        self.assertEqual(d['GESTION']['Zuban']['aprob'][-1],35.1)
        self.assertEqual(d['GESTION']['Zuban']['desaprob'][-1],63.8)
        self.assertNotIn('Zuban',d['IMG'])
        self.assertIsNone(d['ANTECEDENTES']['IMG']['Zuban']['pos'][-1])
        self.assertTrue(any(v is not None for v in d['ANTECEDENTES']['IMG']['Zuban']['pos'][:-1]))
        self.assertIsNone(d['IMG']['Equipo Mide']['pos'][-1])
        self.assertIsNone(d['GESTION']['Equipo Mide']['aprob'][-1])
    def test_pares_excepciones_y_brechas(self):
        d=self.d
        self.assertEqual(sum(p['cons']=='Isasi-Burdman' for p in d['PARES']['pares']),10)
        self.assertEqual(sum(p['cons']=='Pulso Research' for p in d['PARES']['pares']),6)
        self.assertEqual(sum(p['cons']=='Zuban Córdoba' and p['mes']=='Dic-26' for p in d['PARES']['pares']),2)
        self.assertTrue(all(p['mes'] in d['MI'] for p in d['PARES']['pares']))
        self.assertFalse(any(p['cons']=='Zuban Córdoba' and p['hasta']=='Dic-26' for p in d['PARES']['cambios']))
        for p in d['PARES']['cambios']:
            expected='converge' if abs(p['brecha1'])<abs(p['brecha0']) else 'diverge' if abs(p['brecha1'])>abs(p['brecha0']) else 'estable'
            self.assertEqual(p['convergencia'],expected)
    def test_preservar_historicos_sin_publicar(self):
        with (ROOT/'data/radar_trazabilidad.csv').open() as f:trace=list(csv.DictReader(f))
        self.assertFalse(any(t['base']=='nivel2_indicadores' and t['fila'] in {str(i) for i in range(2750,2772)} for t in trace))
        with (ROOT/'data/bases/nivel2_identidades.tsv').open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
        self.assertGreaterEqual(len(rows),2770)
        self.assertEqual(rows[2769]['id_registro'],'N2-002771')
