import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]

class Secciones(HTMLParser):
    def __init__(self):
        super().__init__()
        self.panel=None
        self.ids=[]
        self.ubicacion={}
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='section': self.panel=attrs.get('id')
        if attrs.get('id'):
            self.ids.append(attrs['id'])
            self.ubicacion[attrs['id']]=self.panel
    def handle_endtag(self,tag):
        if tag=='section': self.panel=None

class VotoPresentacion(unittest.TestCase):
    def test_ubicaciones_y_enlaces(self):
        html=(ROOT/'index.html').read_text()
        p=Secciones();p.feed(html)
        self.assertFalse([x for x,n in Counter(p.ids).items() if n>1])
        for x in ('imagenVariacion','tablaVar'):
            self.assertEqual(p.ubicacion[x],'tab-imagen')
        for x in ('votoCandidatosCards','votoBalotajeCards','votoEspacioCards','votoHistorico','votoOtrasCards','ofiopoPanel','votoFuentes'):
            self.assertEqual(p.ubicacion[x],'tab-voto')
        self.assertIn("if(tab==='voto')renderVotoSecciones()",html)
        self.assertNotIn('LLA · última lectura</div>',html)
    def test_diciembre_no_mezcla_espacio_candidato(self):
        d=json.loads((ROOT/'data/radar_data.json').read_text())
        grupos=d['EVOL']['voto']
        first=grupos[0]['filas']
        for r in first:
            if r['etiqueta'].startswith('Proyección · voto por espacio'):
                self.assertNotIn('Dic-26',r['celdas'])
        self.assertEqual({r['celdas']['Dic-26']['fila']:r['celdas']['Dic-26']['v'] for r in first if 'Dic-26' in r['celdas']},
                         {2725:35.5,2726:31.5,2727:7.4,2728:4.9,2729:10.3,2730:10.4})
        p=next(g for g in grupos if g['titulo']=='Proyección · balotaje Milei–Kicillof')
        self.assertEqual([r['celdas']['Dic-26']['v'] for r in p['filas'] if 'Dic-26' in r['celdas']],[41.3,41.5])
        e=next(g for g in grupos if g['titulo']=='Explanans · balotaje Milei–Kicillof')
        self.assertEqual([r['celdas']['Dic-26']['v'] for r in e['filas']],[43.5,44.4])
        self.assertEqual(d['OFIOPO']['mes'],'Nov-26')
