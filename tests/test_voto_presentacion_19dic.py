import json
import subprocess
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
        for x in ('votoCandidatosCards','votoBalotajeCards','votoEspacioCards','votoEscenarioCards','votoHistorico','votoOtrasCards','ofiopoPanel','votoFuentes'):
            self.assertEqual(p.ubicacion[x],'tab-voto')
        self.assertIn("if(tab==='voto')renderVotoSecciones()",html)
        self.assertNotIn('LLA · última lectura</div>',html)
    def test_lote27_voto_render_solo_nacional(self):
        html=(ROOT/'index.html').read_text()
        d=json.loads((ROOT/'data/radar_data.json').read_text())
        self.assertNotIn('votoPBA',html)
        script=html[html.index('let lote27Economia=[];'):html.index('function renderVotoSecciones(')]
        js="""const assert=require('node:assert/strict');
const hosts=Object.fromEntries(['indicadores','imagen','voto','agenda'].map(t=>['lote27-'+t,{innerHTML:'',hidden:true}]));
const document={getElementById:id=>hosts[id]},esc=v=>String(v??''),fmt=v=>String(v);\n"""+script+"\nrenderLote27("+json.dumps(d['LOTE_27DIC'],ensure_ascii=False)+""");
const voto=hosts['lote27-voto'].innerHTML;
assert(!hosts['lote27-indicadores'].innerHTML);
assert.equal(lote27Economia.length,7);
assert(voto.includes('Zentrix'));
for(const nombre of ['Santa Fe','Gran Mendoza','Doxa Data','Siri & Ortega','PBA','CB Global Data'])assert(!voto.includes(nombre));
assert(!hosts['lote27-imagen'].innerHTML.includes('CB Global Data'));
"""
        r=subprocess.run(['node','-'],input=js,text=True,capture_output=True)
        self.assertEqual(r.returncode,0,r.stderr)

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
        self.assertEqual([r['celdas']['Dic-26']['v'] for r in p['filas'] if 'Dic-26' in r['celdas']],[41.3,41.5,10.5,6.7])
        e=next(g for g in grupos if g['titulo']=='Explanans · balotaje Milei–Kicillof')
        self.assertEqual([r['celdas']['Dic-26']['v'] for r in e['filas']],[43.5,44.4])
        self.assertEqual(d['OFIOPO']['mes'],'Nov-26')


    def test_render_barras_escala_fija_y_cortes_separados(self):
        html=(ROOT/'index.html').read_text()
        d=json.loads((ROOT/'data/radar_data.json').read_text())
        funciones=(html[html.index('function renderOfiOpo(){'):html.index('function renderCifras(){')]
                   +html[html.index('function votoEscala(){'):html.index('function renderEvolCharts(tab){')])
        setup=r"""
const assert=require('node:assert/strict');
const ids=Object.fromEntries(['votoCandidatosCards','votoBalotajeCards','votoEspacioCards','votoEscenarioCards','votoOtrasCards','ofiopoPanel','ofiopoMes','votoHistorico'].map(id=>[id,{innerHTML:'',textContent:'',dataset:{},addEventListener:()=>{}}]));
const document={getElementById:id=>ids[id]};
const fmt=(v,u)=>v==null?'—':(typeof v==='number'?v.toLocaleString('es-AR',{maximumFractionDigits:2}):v)+(u==='%'?'%':'');
const esc=t=>String(t??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
"""
        checks=r"""
renderVotoSecciones();renderOfiOpo();
const first=ids.votoCandidatosCards.innerHTML,bal=ids.votoBalotajeCards.innerHTML,esp=ids.votoEspacioCards.innerHTML,escen=ids.votoEscenarioCards.innerHTML,ofi=ids.ofiopoPanel.innerHTML;
assert.ok(first.includes('Último corte disponible · <b>diciembre de 2026'));
assert.ok(first.includes('Milei +4 pp'));
for(const [label,n] of [['Milei',35.5],['Kicillof',31.5],['Myriam Bregman',7.4],['Maximiliano Pullaro',4.9],['En blanco / impugnado',10.3],['No lo sé',10.4]]){
  assert.ok(first.includes('data-voto-categoria="'+label+'" data-voto-valor="'+n+'"'));
  assert.ok(first.includes('width:'+n+'%;'));
}
assert.ok(first.includes('<details class="det-tab voto-corte-anterior"><summary><b>noviembre de 2026'));
assert.ok(first.includes('Fuente complementaria'));
assert.ok(bal.includes('Kicillof +0,9 pp')&&bal.includes('Kicillof +0,2 pp'));
assert.ok(bal.includes('data-voto-categoria="En blanco / impugnado" data-voto-valor="10.5"')&&bal.includes('data-voto-categoria="No lo sé" data-voto-valor="6.7"'));
assert.ok(esp.includes('Último corte disponible · <b>diciembre de 2026')&&!esp.includes('Analogías')&&escen.includes('Analogías'));
assert.ok(ofi.includes('Suma de categorías: <b>102%')&&ofi.includes('width:61%;')&&!ofi.includes('width:59.8%'));
assert.equal((first.match(/data-voto-pregunta=/g)||[]).length,3);
assert.equal((bal.match(/data-voto-pregunta=/g)||[]).length,4);
assert.equal((esp.match(/data-voto-pregunta=/g)||[]).length,7);
assert.ok(esp.includes('Pulso Research · voto por espacio diciembre')&&esp.includes('Equipo Mide · voto por espacio diciembre'));
assert.ok(!first.includes('Voto a gobernador 2027')&&!esp.includes('Voto a gobernador 2027'));
assert.ok(!first.includes('Provincia de Buenos Aires')&&!esp.includes('Provincia de Buenos Aires'));
"""
        js=(setup+'const EVOL='+json.dumps(d['EVOL'],ensure_ascii=False)+';const OFIOPO='
            +json.dumps(d['OFIOPO'],ensure_ascii=False)+';'+funciones+checks)
        r=subprocess.run(['node','-'],input=js,text=True,capture_output=True)
        self.assertEqual(r.returncode,0,r.stderr)
