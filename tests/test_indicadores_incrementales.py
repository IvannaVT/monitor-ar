import copy, json, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import actualizar_indicadores as a

class Automaticos(unittest.TestCase):
    def setUp(self):
        # Snapshot fijo: el real cambia con cada corrida automática y no debe frenar el build.
        self.d=a.load(a.BASE)
        self.s={'rows':[{'metric':k,'period':'2026-11','value':v,'observed':'2026-12-16'}
                        for k,v in (('IPC_NUCLEO',1.4),('IPC_REGULADOS',2.6))],
                'calendar':[{'modulo':'IPC Nación','mes':'Dic-26'},{'modulo':'ICC','mes':'Ene-27'}]}
    def test_preview_nov(self):
        d=a.overlay(self.d,self.s)
        self.assertEqual(d['IPC'][-1],1.5)
        self.assertEqual(d['ICC'][-1],42.95)
        self.assertEqual(d['ICC'][d['MESI'].index('Nov-26')],40.99)
        self.assertEqual(d['IPC_NUCLEO'][-1],1.4)
        self.assertEqual(d['GESTION'],self.d['GESTION'])
        self.assertEqual(d['IMG'],self.d['IMG'])
    def test_new_month_missing_regions(self):
        s=copy.deepcopy(self.s)
        s['rows'] += [{'metric':'ICC','period':'2027-01','value':42,'observed':'2027-01-22'},
                      {'metric':'ICC_VAR','period':'2027-01','value':2.5,'observed':'2027-01-22'}]
        d=a.overlay(self.d,s)
        self.assertEqual(d['KPI']['ICC']['valor'],42)
        self.assertEqual(d['KPI']['ICC']['var_oficial']['valor'],2.5)
        self.assertIsNone(d['ICC_CABA_13'][-1])
        self.assertEqual(d['KPI']['ICG']['mes'],'Dic-26')
        self.assertNotIn('ICC',[c['modulo'] for c in d['ENCABEZADO']['proximos']])
        self.assertEqual(d['META']['corte']['fecha'],'2027-01-22')
    def test_new_ipc_null_not_old(self):
        s=copy.deepcopy(self.s)
        s['rows'].append({'metric':'IPC','period':'2026-12','value':1.7,'observed':'2027-01-14'})
        d=a.overlay(self.d,s)
        self.assertEqual(d['IPC'][-1],1.7)
        self.assertIsNone(d['IPC_NUCLEO'][-1])
        self.assertIsNone(d['IPCBA_FULL'][-1])
        self.assertEqual(d['IPC_ACUM'][-1],28.3)
        self.assertNotIn('IPC Nación',[c['modulo'] for c in d['ENCABEZADO']['proximos']])
    def test_no_rounding_override(self):
        row={'metric':'ICC','period':'2026-11','value':41.0}
        self.assertEqual(a.merge_snapshot(self.d,self.s,[row],'2026-12-16'),self.s)
    def test_csv(self):
        self.assertEqual(a.parse_csv(b'fecha,valor\n2026-11-01,40.99\n'),{'2026-11':40.99})
        with self.assertRaises(ValueError):a.parse_csv(b'fecha,valor\n2026-11-01,1\n2026-11-30,2\n')
    def test_no_future_or_gap(self):
        for p in ('2027-01','2027-03'):
            with self.assertRaises(ValueError):
                a.merge_snapshot(self.d,self.s,[{'metric':'ICC','period':p,'value':42}],'2026-12-16')

    def test_metadata(self):
        raw='<p>Próximo dato</p><p>22 de diciembre de 2026 (estimado)</p><p>Actualizado</p><p>19 de noviembre de 2026</p>'.encode()
        self.assertEqual(a.metadata(raw),{'source_updated':'2026-11-19','next_date':'2026-12-22'})
    def test_ipc_ia_uses_full_axis(self):
        incoming=[{'metric':'IPC_IA','period':'2026-12','value':30}]
        snap=a.merge_snapshot(self.d,self.s,incoming,'2027-01-14')
        self.assertEqual(a.overlay(self.d,snap)['IPC_IA_9'][-1],30)
    def test_icg_argentinadatos(self):
        raw=b'[{"fecha":"2026-11-01","valor":2.035244},{"fecha":"2026-12-01","valor":1.94}]'
        self.assertEqual(a.parse_icg(raw),{'2026-11':2.04,'2026-12':1.94})
        for bad in (b'[]',b'{}',b'[{"fecha":"2026-12-01","valor":9}]',b'[{"fecha":"2026-12-15","valor":2}]',
                    b'[{"fecha":"2026-12-01","valor":2},{"fecha":"2026-12-01","valor":2}]'):
            with self.assertRaises(ValueError):a.parse_icg(bad)
    def confidence(self,icg,next_date):
        page=('<p>Próximo dato</p><p>'+next_date+'</p>').encode()
        def fetch(url):
            if url==a.ICG_API:return icg
            return page if '/serie/' in url else b'fecha,valor\n2026-11-01,2.0\n'
        real,a.fetch=a.fetch,fetch
        try:return a.confidence()
        finally:a.fetch=real
    def test_icg_new_month_then_official_variation(self):
        # Llega el nivel con Monitor Argy atrasado; después cambia el redondeo y llega la variación.
        icg=lambda v:('[{"fecha":"2026-12-01","valor":1.94},{"fecha":"2027-01-01","valor":%s}]'%v).encode()
        rows,cal=self.confidence(icg(2.01),'22 de febrero de 2027')
        s=a.merge_snapshot(self.d,self.s,[r for r in rows if r['metric'].startswith('ICG')],'2027-01-28')
        q=a.overlay(self.d,s)['KPI']['ICG']
        self.assertEqual((q['mes'],q['valor'],q['anterior'],q['var_oficial']),('Ene-27',2.01,1.94,None))
        self.assertEqual([c['mes'] for c in cal if c['modulo']=='ICG'],['Feb-27'])
        rows,cal=self.confidence(icg(2.012345),'22 de enero de 2027')
        self.assertEqual([c for c in cal if c['modulo']=='ICG'],[])
        rows=[r for r in rows if r['metric']=='ICG']+[{'metric':'ICG_VAR','period':'2027-01','value':3.6}]
        s=a.merge_snapshot(self.d,s,rows,'2027-02-03')
        self.assertEqual(a.overlay(self.d,s)['KPI']['ICG']['var_oficial']['valor'],3.6)
    def test_missing_icg(self):
        d=a.overlay(self.d,self.s);old={'icg':[{'fecha':'2026-11-01'}]};new={'icg':[{'fecha':'2026-12-01'}]}
        self.assertEqual(a.missing_icg(d,old,'2026-12-29'),('2026-11',[]))
        expected,where=a.missing_icg(d,old,'2027-01-01')
        self.assertEqual((expected,len(where)),('2026-12',1))
        self.assertEqual(a.missing_icg(d,new,'2027-01-31')[1],[])
        self.assertEqual(len(a.missing_icg(d,new,'2027-02-01')[1]),2)
