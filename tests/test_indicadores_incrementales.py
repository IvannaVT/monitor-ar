import copy, json, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import actualizar_indicadores as a

class Automaticos(unittest.TestCase):
    def setUp(self):
        self.d=a.load(a.BASE);self.s=a.load(a.SNAP)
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
        self.assertEqual(d['KPI']['ICG']['mes'],'Nov-26')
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
