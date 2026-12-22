import csv,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class Caba19Dic(unittest.TestCase):
 def test_proyeccion_puntual(self):
  d=json.loads((ROOT/'data/caba_data.json').read_text())
  self.assertFalse(d['imagen_elegible_longitudinal'])
  self.assertEqual(len(d['imagen_nov']),12)
  img={x['nombre']:x for x in d['imagen_nov']}
  self.assertEqual(img['Patricia Bullrich']['neg']['v'],34.3)
  self.assertEqual(img['Horacio Rodríguez Larreta']['pos']['v'],17)
  self.assertEqual(img['Jorge Macri']['neg']['v'],39.8)
  self.assertEqual(d['balance_milei_nov']['v'],-3.8)
  self.assertEqual(len(d['outsiders_nov']),8)
  self.assertEqual(sum(len(x)-1 for x in d['outsiders_nov']),24)
  self.assertEqual(d['gestion_aresco_jul']['positiva']['v'],56.5)
  self.assertEqual(d['gestion_aresco_jul']['negativa']['v'],42.9)
  self.assertIn('reserva',d['gestion_aresco_jul'])
  self.assertEqual(next(x for x in d['jefatura']['series'] if x['nombre']=='Horacio Rodríguez Larreta')['puntos']['Nov']['v'],4.7)
  self.assertEqual(next(x for x in d['jefatura']['series'] if x['nombre']=='Otro')['puntos']['Nov']['v'],16.2)
  with (ROOT/'data/bases/nivel2_extracto_caba.tsv').open() as f: rows=list(csv.DictReader(f,delimiter='\t'))
  pts=[p for x in d['imagen_nov'] for p in (x['pos'],x['neg'])]+[p for x in d['outsiders_nov'] for k,p in x.items() if k!='nombre']+[d['gestion_aresco_jul']['positiva'],d['gestion_aresco_jul']['negativa'],d['balance_milei_nov']]
  lookup={r['id_registro']:r for r in rows}
  for p in pts:
   r=lookup[p['id']];self.assertEqual(p['v'],float(r['resultado']));self.assertEqual(p['fila'],int(r['fila']))
  self.assertEqual({p['fila'] for p in pts if p['fila']>=2772},set(range(2772,2815)))
 def test_explanans_apertura_territorial(self):
  d=json.loads((ROOT/'data/caba_data.json').read_text())
  e=d['explanans_caba_dic']
  self.assertFalse(e['serie'])
  self.assertEqual(e['comparabilidad'],'MEDIA')
  self.assertIn('casos y margen propios de CABA no informados',e['muestra'])
  pts=[p for g in e['grupos'] for p in g['puntos']]
  self.assertEqual(len(pts),39)
  self.assertEqual({p['fila'] for p in pts},set(range(2815,2854)))
  with (ROOT/'data/bases/nivel2_extracto_caba.tsv').open() as f: rows={r['id_registro']:r for r in csv.DictReader(f,delimiter='\t')}
  for p in pts:
   r=rows[p['id']];self.assertEqual(p['v'],float(r['resultado'].replace(',','.')));self.assertEqual(p['indicador'],r['id_indicador'])
  for g in e['grupos']:
   self.assertAlmostEqual(sum(p['v'] for p in g['puntos'] if p['unidad']=='%'),100)
  self.assertEqual(e['grupos'][-1]['puntos'][1]['v'],45.8)
  self.assertIn('900 CATI',d['gestion_aresco_jul']['tecnica'])
 def test_survei_dos_escenarios(self):
  d=json.loads((ROOT/'data/caba_data.json').read_text());sv=d['survei_nov']
  self.assertFalse(sv['serie']);self.assertEqual(sv['comparabilidad'],'MEDIA');self.assertEqual(sv['muestra'],'440 casos')
  self.assertEqual(sv['margen'],'No informado')
  self.assertEqual([len(g['puntos']) for g in sv['grupos']],[10,7])
  with (ROOT/'data/bases/nivel2_extracto_caba.tsv').open() as f: rows={r['id_registro']:r for r in csv.DictReader(f,delimiter='\t')}
  pts=[p for g in sv['grupos'] for p in g['puntos']]
  self.assertEqual({p['fila'] for p in pts},set(range(2854,2871)))
  for p in pts:
   r=rows[p['id']];self.assertEqual(p['v'],float(r['resultado']));self.assertEqual(p['categoria'],r['categoria_respuesta']);self.assertEqual(p['indicador'],r['id_indicador'])
  for g in sv['grupos']:self.assertAlmostEqual(sum(p['v'] for p in g['puntos']),100)
  self.assertEqual(sv['grupos'][0]['puntos'][0]['v'],29.5);self.assertEqual(sv['grupos'][1]['puntos'][0]['v'],35.4)
  self.assertEqual(d['outsiders_tema'],'Política y elecciones')
  self.assertTrue(all(rows[f'N2-{i:06d}']['tema']=='Política y elecciones' for i in range(2789,2813)))
 def test_identidades_ampliadas(self):
  with (ROOT/'data/bases/nivel2_identidades.tsv').open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
  # Preservar el corte CABA 19/12 como prefijo y verificar el registro íntegro actualizado.
  self.assertEqual(len(rows[:2869]),2869)
  self.assertEqual(rows[2868]['id_registro'],'N2-002870')
  with (ROOT/'data/bases/nivel2_estado_filas.tsv').open() as f: estado=list(csv.DictReader(f,delimiter='\t'))
  self.assertEqual([(r['fila'],r['id_registro']) for r in rows],[(r['fila'],r['id_registro']) for r in estado])
  self.assertEqual(len({r['id_registro'] for r in rows}),len(rows))
if __name__=='__main__':unittest.main()
