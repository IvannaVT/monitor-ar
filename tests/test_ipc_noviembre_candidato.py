import csv,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class IPCNoviembre(unittest.TestCase):
    def test_noviembre(self):
        d=json.loads((ROOT/'data/radar_data.json').read_text())
        for k,e,v in [('IPC','MIPC',1.5),('IPC_FULL','MINFL',1.5),('IPC_ACUM','MIPCACUM',28.3),('IPC_IA','MIIA',31.9),('IPC_IA_9','MIPCACUM',31.9),('BRECHA','MBRECHA',0.1),('BRECHA_ACUM','MIPCACUM',-0.2),('IPCBA_FULL','MINFL',1.6),('IPCBA_ACUM_FULL','MIPCACUM',28.1)]:
            self.assertEqual(len(d[k]),len(d[e]),k)
            self.assertEqual(d[k][d[e].index('Nov-26')],v,k)
        self.assertFalse(any(x['modulo']=='IPC Nación' and x['mes']=='Nov-26' for x in d['ENCABEZADO']['proximos']))
        x=next(x for x in d['ENCABEZADO']['publicados'] if x['nombre']=='IPC Nacional')
        self.assertEqual(x['valor'],1.5)
        self.assertEqual(x['fecha'],'15 dic')
        with (ROOT/'data/radar_trazabilidad.csv').open() as f: rows=list(csv.DictReader(f))
        for k in ['IPC','IPC_FULL','IPC_ACUM','IPC_IA','IPC_IA_9']:
            r=[x for x in rows if x['ruta']==k and x['mes']=='Nov-26']
            self.assertEqual(len(r),1,k)
            self.assertIn('ipc_12_26B18011914A.pdf',r[0]['url_fuente'])
        html=(ROOT/'index.html').read_text()
        section=html.split('<!-- IPC Nacional -->')[1].split('<!-- IPCBA CABA -->')[0]
        for s in ('nov-26','1,5%','1,4%','2,6%','28,3%','31,9%','15/12'): self.assertIn(s,section)
        self.assertNotIn('IPC Nación nov pendiente',html)
if __name__=='__main__': unittest.main()
