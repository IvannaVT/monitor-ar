"""Capa de actualización oficial del producto. No escribe N1/N2 ni series de opinión."""
import argparse, copy, csv, hashlib, io, json, math, re
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / 'data/radar_data.json'
SNAP = ROOT / 'data/indicadores_incrementales.json'
RESPALDO = ROOT / 'data/indicadores_api.json'
# Mismo origen que el gráfico histórico (scripts/indicadores_api.js).
ICG_API = 'https://api.argentinadatos.com/v1/politica/indices/confianza-gobierno'
HOSTS = {'monitorargy.com':('monitorargy.com','www.monitorargy.com'),
         'api.argentinadatos.com':('api.argentinadatos.com',)}
MONTHS = 'Ene Feb Mar Abr May Jun Jul Ago Sep Oct Nov Dic'.split()
SPANISH = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
SLUGS = {'ICC':'confianza_consumidor','ICC_VAR':'confianza_consumidor_mensual',
         'ICG':'confianza_gobierno','ICG_VAR':'confianza_gobierno_mensual'}
GROUPS = {
 'MIPC':['IPC','IPC_NUCLEO','IPC_REGULADOS'],
 'MINFL':['IPC_FULL','IPCBA_FULL'],
 'MIPCACUM':['IPC_ACUM','IPCBA_ACUM_FULL','BRECHA_ACUM','IPC_IA_9','IPCBA_ACUM_9','IPCBA_IA_9'],
 'TIPCBA_MES':['TIPCBA_IA','TIPCBA_BIENES','TIPCBA_SERV','TIPCBA_ESTAC','TIPCBA_REG','TIPCBA_VAR','TIPCBA_ACUM'],
 'MESI':['ICC','ICG','ICC_CABA_13','ICC_INT_13','ICC_GBA_14'],
 'MIIA':['IPC_IA'],
 'MBRECHA':['BRECHA']}
ROUTES = {
 'IPC':[('MIPC','IPC'),('MINFL','IPC_FULL')],
 'IPC_IA':[('MIIA','IPC_IA'),('MIPCACUM','IPC_IA_9')],
 'IPC_ACUM':[('MIPCACUM','IPC_ACUM')],
 'IPC_NUCLEO':[('MIPC','IPC_NUCLEO')],'IPC_REGULADOS':[('MIPC','IPC_REGULADOS')],
 'IPCBA':[('MINFL','IPCBA_FULL'),('TIPCBA_MES','TIPCBA_VAR')],
 'IPCBA_IA':[('TIPCBA_MES','TIPCBA_IA'),('MIPCACUM','IPCBA_IA_9')],
 'IPCBA_ACUM':[('TIPCBA_MES','TIPCBA_ACUM'),('MIPCACUM','IPCBA_ACUM_FULL'),('MIPCACUM','IPCBA_ACUM_9')],
 **{k:[('TIPCBA_MES',k)] for k in ('TIPCBA_BIENES','TIPCBA_SERV','TIPCBA_ESTAC','TIPCBA_REG')},
 **{k:[('MESI',k)] for k in ('ICC','ICG','ICC_CABA_13','ICC_INT_13','ICC_GBA_14')}}
SOURCE = {'IPC':'INDEC','IPCBA':'IDECBA','ICC':'UTDT CIF','ICG':'UTDT Escuela de Gobierno'}
MODULE = {'IPC':'IPC Nación','IPCBA':'IPCBA CABA','ICC':'ICC','ICG':'ICG'}

def label(p):
    d=date.fromisoformat(p+'-01')
    return MONTHS[d.month-1]+'-'+str(d.year)[-2:]

def iso(m):
    a,b=m.split('-');return '20'+b+'-%02d'%(MONTHS.index(a)+1)

def next_month(p):
    y,m=map(int,p.split('-'));return '%04d-%02d'%(y+(m==12),m%12+1)

def valid_value(k,v):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v):
        raise ValueError('Valor inválido: '+k)
    if k=='ICC' and not 0<=v<=100 or k=='ICG' and not 0<=v<=5:
        raise ValueError('Escala inválida: '+k)
    if k not in ROUTES and k not in ('ICC_VAR','ICG_VAR'):
        raise ValueError('Métrica desconocida: '+k)
    return v

def fetch(url):
    with urlopen(Request(url,headers={'User-Agent':'MonitorAR/1.0'}),timeout=45) as r:
        if urlparse(r.url).hostname not in HOSTS[urlparse(url).hostname]:
            raise ValueError('Redirección ajena a fuente autorizada')
        b=r.read(10_000_001)
        if len(b)>10_000_000: raise ValueError('Respuesta excesiva')
        return b

def parse_csv(raw):
    text=raw.decode('utf-8-sig')
    reader=csv.DictReader(io.StringIO(text),delimiter=';' if ';' in text.splitlines()[0] else ',')
    fields=reader.fieldnames or []
    dk=next((x for x in ('fecha','date','periodo') if x in fields),None)
    vk=next((x for x in ('valor','value') if x in fields),None)
    if not dk or not vk: raise ValueError('CSV de confianza: cambió esquema '+str(fields))
    out={}
    for r in reader:
        ds=r[dk].strip()
        if re.fullmatch(r'\d{4}-\d{2}',ds): ds+='-01'
        p=date.fromisoformat(ds[:10]).isoformat()[:7]
        if not r[vk].strip(): continue
        if p in out: raise ValueError('Mes duplicado '+p)
        out[p]=float(r[vk].strip().replace(',','.'))
    if not out: raise ValueError('CSV vacío')
    return out

def parse_icg(raw):
    # Dos decimales, la precisión del informe de UTDT: la API publica primero el valor
    # redondeado y después lo reemplaza por el extendido, y eso no es una revisión.
    data=json.loads(raw.decode('utf-8'))
    if not isinstance(data,list) or not data:raise ValueError('ICG: respuesta inesperada')
    out={}
    for r in data:
        if date.fromisoformat(r['fecha']).day!=1:raise ValueError('ICG: período inválido '+r['fecha'])
        p=r['fecha'][:7]
        if p in out:raise ValueError('Mes duplicado '+p)
        out[p]=round(valid_value('ICG',r['valor']),2)
    return out

class Text(HTMLParser):
    def __init__(self):
        super().__init__();self.parts=[];self.hidden=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):self.hidden+=1
    def handle_endtag(self,tag):
        if tag in ('script','style'):self.hidden=max(0,self.hidden-1)
    def handle_data(self,data):
        if not self.hidden:self.parts.append(data)
    def text(self):return ' '.join(' '.join(self.parts).split())

def metadata(raw):
    parser=Text();parser.feed(raw.decode('utf-8'));text=parser.text()
    pattern=r'(\d{1,2}) de ('+'|'.join(SPANISH)+r') de (\d{4})'
    # La fecha de actualización de la fuente no se interpreta como fecha oficial.
    def read(field):
        m=re.search(field+r'\s*'+pattern,text,re.I)
        if not m:return None
        return date(int(m[3]),SPANISH.index(m[2].lower())+1,int(m[1])).isoformat()
    return {'source_updated':read('Actualizado'), 'next_date':read('Próximo dato')}

def confidence():
    result=[];calendar=[]
    for k,slug in SLUGS.items():
        # Nivel del ICG: ArgentinaDatos. La variación oficial sólo está en Monitor Argy.
        url=ICG_API if k=='ICG' else 'https://monitorargy.com/data/csv/'+slug+'.csv'
        raw=fetch(url)
        values=parse_icg(raw) if k=='ICG' else parse_csv(raw)
        meta=metadata(fetch('https://monitorargy.com/serie/'+slug)) if k in ('ICC','ICG') else {}
        latest=max(values)
        for p,v in values.items():
            if p>='2026-01':
                result.append({'metric':k,'period':p,'value':valid_value(k,v),'source_url':url,
                               'sha256':hashlib.sha256(raw).hexdigest(),'quality':'MEDIA','producer':SOURCE[k[:3]],
                               # Es la fecha de Monitor Argy: no describe a ArgentinaDatos.
                               'source_updated':meta.get('source_updated') if p==latest and k!='ICG' else None})
        if meta.get('next_date'):
            p=next_month(latest);dt=meta['next_date']
            # Período y fecha estimada vienen de fuentes distintas: deben corresponderse.
            if k=='ICG' and dt[:7]!=p:continue
            calendar.append({'modulo':k,'mes':label(p),'icono':'🎯' if k=='ICC' else '🏛️',
                             'nombre':k+' UTDT','periodo':label(p).lower(),'fecha':dt+' · estimado',
                             'date_iso':dt,'fuente':SOURCE[k],'metodo':'Fecha estimada, no confirmada',
                             'clase':'upcoming'})
    return result,calendar

def inflation(path):
    doc=json.loads(Path(path).read_text(encoding='utf-8'))
    out=[]
    for r in doc['observaciones']:
        k={'INDEC':'IPC','IDECBA':'IPCBA'}[r['productor']]
        if urlparse(r['fuente_url']).hostname not in ('indec.gob.ar','www.indec.gob.ar','estadisticaciudad.gob.ar','www.estadisticaciudad.gob.ar'):
            raise ValueError('IPC sin origen oficial')
        for suffix,field in (('','variacion_mensual'),('_IA','variacion_interanual'),('_ACUM','variacion_acumulada')):
            v=r.get(field)
            if v is not None:
                out.append({'metric':k+suffix,'period':r['periodo_referencia'],'value':valid_value(k+suffix,v),
                            'source_url':r['fuente_url'],'sha256':r['fuente_sha256'],'quality':'ALTA','producer':SOURCE[k],
                            'publication_date':r.get('fecha_publicacion')})
    return out

def current(d,k,p):
    if k in ('ICC_VAR','ICG_VAR'):
        v=d['KPI'][k[:3]].get('var_oficial')
        return v['valor'] if v and v['mes']==label(p) else None
    for ax,series in ROUTES[k]:
        if label(p) in d[ax] and series in d:
            v=d[series][d[ax].index(label(p))]
            if v is not None:return v
    return None

def extend(d,axis,p):
    for s in GROUPS[axis]:
        d.setdefault(s,[None]*len(d[axis]))
        if len(d[s])!=len(d[axis]):raise ValueError('Eje inconsistente '+s)
    while iso(d[axis][-1])<p:
        m=next_month(iso(d[axis][-1]))
        d[axis].append(label(m))
        for s in GROUPS[axis]:d[s].append(None)
    return d[axis].index(label(p)) if label(p) in d[axis] else None

def merge_snapshot(base,old,incoming,observed):
    # Sólo nuevas celdas. Revisiones de valores ya publicados requieren decisión.
    rows={(r['metric'],r['period']):r for r in old['rows']}
    merged=overlay(base,old)
    for r in sorted(incoming,key=lambda r:(r['period'],r['metric'])):
        k,p,v=r['metric'],r['period'],r['value']
        valid_value(k,v);date.fromisoformat(p+'-01')
        if p>observed[:7]:raise ValueError('Período futuro '+p)
        if (k,p) in rows:
            if rows[k,p]['value']!=v:raise ValueError('Revisión pendiente '+k+' '+p)
            continue
        main=k[:-4] if k.endswith('_VAR') else k
        if k in ('ICC_VAR','ICG_VAR'):
            latest=max(iso(m) for m,vv in zip(merged['MESI'],merged[main]) if vv is not None)
        else:
            latest=max((iso(m) for ax,s in ROUTES[k] for m,vv in zip(merged[ax],merged.get(s,[])) if vv is not None),default='2026-10')
        if current(merged,k,p) is not None or p<latest:continue
        if p>next_month(latest):raise ValueError('Hueco en '+k+' '+p)
        rows[k,p]={**r,'observed':observed}
        merged=overlay(base,{'rows':list(rows.values()),'calendar':[]})
    return {'rows':sorted(rows.values(),key=lambda r:(r['period'],r['metric'])),'calendar':old.get('calendar',[])}

def overlay(base,snapshot):
    d=copy.deepcopy(base); rows=snapshot['rows'];by={}
    for r in rows:
        k,p,v=r['metric'],r['period'],valid_value(r['metric'],r['value'])
        if (k,p) in by:raise ValueError('Duplicado incremental '+k+' '+p)
        by[k,p]=r
        if k not in ROUTES:continue
        for ax,s in ROUTES[k]:
            i=extend(d,ax,p)
            if i is None:continue
            # Una base maestra más completa tiene precedencia.
            if d[s][i] is None:d[s][i]=v
    # Derivadas sólo con ambos valores del mismo período.
    for ax,a,b,target in [('MINFL','IPCBA_FULL','IPC_FULL','BRECHA'),('MIPCACUM','IPCBA_ACUM_FULL','IPC_ACUM','BRECHA_ACUM')]:
        for i,m in enumerate(d[ax]):
            x,y=d[a][i],d[b][i]
            if x is None or y is None:continue
            if target=='BRECHA':
                j=extend(d,'MBRECHA',iso(m))
                if j is not None:d[target][j]=round(x-y,1)
            else:d[target][i]=round(x-y,1)
    for k in ('ICC','ICG'):
        i=max(i for i,v in enumerate(d[k]) if v is not None)
        m=d['MESI'][i];v=d[k][i];q=d['KPI'][k]
        if q['mes']!=m:
            q.update(mes=m,valor=v,var_oficial=None)
            if k=='ICG':
                vals=[x for x in d[k][max(0,i-11):i+1] if x is not None]
                q.update(anterior=d[k][i-1] if i else None,max12=max(vals),min12=min(vals))
        r=by.get((k+'_VAR',iso(m)))
        if r and q.get('var_oficial') is None:
            q['var_oficial']={'mes':m,'valor':r['value'],'fuente':SOURCE[k]}
    # Encabezado: fecha de consulta no es fecha de publicación.
    for t in d['ENCABEZADO']['publicados']:
        s=t.get('serie'); ax=t.get('eje')
        if s not in ('IPC','IPCBA_FULL','ICC','ICG'):continue
        k='IPCBA' if s=='IPCBA_FULL' else s
        i=max(i for i,v in enumerate(d[s]) if v is not None);m=d[ax][i];v=d[s][i]
        if m.lower()!=t['periodo']:
            r=by[k,iso(m)]
            t.update(valor=v,periodo=m.lower(),fecha=r.get('publication_date') or ('Actualizado '+r['source_updated'] if r.get('source_updated') else ''),
                     secundaria='',nota='Fuente original: '+SOURCE[k]+'; fecha exacta de publicación no acreditada' if not r.get('publication_date') else '')
        elif s=='ICG' and t.get('fecha','').startswith('campo'):
            t['fecha']=''
    # Fechas estimadas explícitas, nunca inventadas para meses posteriores.
    cal=snapshot.get('calendar',[])+d['ENCABEZADO']['proximos']
    seen=set();proximos=[]
    for c in cal:
        key=(c['modulo'],c['mes'])
        if key in seen:continue
        seen.add(key)
        k=next((k for k,v in MODULE.items() if v==c['modulo']),None)
        if k and current(d,k,iso(c['mes'])) is not None:continue
        proximos.append(c)
    d['ENCABEZADO']['proximos']=proximos
    if rows:
        dt=max(r['observed'] for r in rows)
        if dt>d['META']['corte']['fecha']:
            d['META']['corte']['fecha']=dt
            d['META']['corte']['etiqueta']='Actualizado al '+dt
    # Mantener tendencia histórica y distinguir última lectura.
    for item in d.get('SEMAFORO',[]):
        k=next((k for k in ('ICG','ICC') if item['indicador'].startswith(k+' ·')),None)
        if k:
            q=d['KPI'][k]
            if item['ultima'].get('mes')!=q['mes']:
                item['nota']='Última lectura: '+q['mes']+'. La tendencia corresponde al período histórico indicado; no se recalcula automáticamente.'
            item['ultima'].update(valor=q['valor'],mes=q['mes'])
        elif item['indicador']=='ICC CABA':
            i=max(i for i,v in enumerate(d['ICC_CABA_13']) if v is not None)
            item['ultima'].update(valor=d['ICC_CABA_13'][i],mes=d['MESI'][i])
    return d

def missing_icg(d,respaldo,today):
    # UTDT difunde el ICG dentro del mismo mes: al cerrar el mes, tiene que estar.
    y,m=map(int,today[:7].split('-'))
    expected='%04d-%02d'%(y-(m==1),(m-2)%12+1)
    last={'el panel principal':max(iso(m) for m,v in zip(d['MESI'],d['ICG']) if v is not None),
          'la copia de respaldo del gráfico histórico':max(r['fecha'] for r in respaldo['icg'])[:7]}
    return expected,[k+' (último dato: '+label(p)+')' for k,p in last.items() if p<expected]

def load(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def save(path,obj):Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--refresh',action='store_true')
    ap.add_argument('--inflation')
    ap.add_argument('--confidence',action='store_true')
    ap.add_argument('--output')
    ap.add_argument('--missing-icg',metavar='ARCHIVO',help='escribe el aviso de ICG faltante; vacío si está al día')
    a=ap.parse_args();base=load(BASE);snap=load(SNAP)
    if a.refresh:
        rows=inflation(a.inflation) if a.inflation else []
        cal=[]
        if a.confidence:
            incoming,cal=confidence();rows+=incoming
        snap=merge_snapshot(base,snap,rows,datetime.now(ZoneInfo('America/Argentina/Buenos_Aires')).date().isoformat())
        if cal:
            # Conservar sólo la próxima fecha vigente por indicador.
            snap['calendar']=[c for c in snap['calendar'] if c['modulo'] not in {x['modulo'] for x in cal}]+cal
        save(SNAP,snap)
    if a.output:save(a.output,overlay(base,snap))
    if a.missing_icg:
        today=datetime.now(ZoneInfo('America/Argentina/Buenos_Aires')).date().isoformat()
        p,where=missing_icg(overlay(base,snap),load(RESPALDO),today)
        Path(a.missing_icg).write_text('Falta el ICG de '+label(p)+' en:\n\n'+''.join('- '+w+'\n' for w in where)
            +'\nFuente consultada: '+ICG_API+'\n' if where else '',encoding='utf-8')

if __name__=='__main__':main()
