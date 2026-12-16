"""Verifica que Netlify sirva los indicadores del build aprobado; falla si queda viejo."""
import hashlib,json,sys,time
from pathlib import Path
from urllib.request import Request,urlopen
URL='https://monitor-ar-ivannavt.netlify.app/data/radar_data.json'
KEYS=('META','ENCABEZADO','KPI','MIPC','IPC','IPCBA_FULL','ICC','ICG','IPC_IA_9','IPC_ACUM')
def projection(d):
    out={k:d[k] for k in KEYS if k!='META'}
    out['corte']=d['META']['corte']['fecha']
    return out
def main():
    expected=projection(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')))
    for n in range(12):
        try:
            with urlopen(Request(URL+'?verify='+str(time.time_ns()),headers={'Cache-Control':'no-cache'}),timeout=20) as r:
                if projection(json.load(r))==expected:
                    print('Netlify: datos publicados coinciden');return
        except (OSError,ValueError,KeyError) as e:
            print('Consulta Netlify:',type(e).__name__)
        if n<11:time.sleep(30)
    sys.exit('Netlify no refleja el build; revisar despliegue')
if __name__=='__main__':main()
