"""Comprueba los informes MT5 en castellano y genera un libro de operaciones y otro de sesiones."""
from pathlib import Path
import re,html,csv,datetime as dt, json,sys,collections,hashlib,configparser
import numpy as np
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/'lab'
DEST=ROOT/'resultados'
def num(s):
 return Decimal(s.replace(' ','').replace('\xa0','').replace(',','.'))
def parse(p):
 raw=p.read_text(encoding='utf-16')
 return [[html.unescape(re.sub('<[^>]*>','',s)).strip() for s in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',row,re.S|re.I)] for row in re.findall(r'<tr.*?>(.*?)</tr>',raw,re.S|re.I)]
def markets(a,b):
 days={}
 if not (LAB/'USTEC'/f'{a.year}.npy').exists() and (DEST/'calendario.csv').exists():
  with (DEST/'calendario.csv').open(encoding='utf-8-sig') as f:
   return {d:list(map(int,v)) for d,*v in list(csv.reader(f))[1:] if a.isoformat()<=d<b.isoformat()}
 for y in [*range(a.year,b.year+1),'extra','post']:
  p=LAB/'USTEC'/f'{y}.npy'
  if not p.exists():continue
  t=np.load(p,mmap_mode='r')[:,0]
  dates,inds,n=np.unique(t//1440,return_index=True,return_counts=True)
  for d,i,count in zip(dates,inds,n):
   stamp=dt.date(1970,1,1)+dt.timedelta(days=int(d))
   if a<=stamp<b:
    assert stamp.isoformat() not in days
    days[stamp.isoformat()]=[int(count),int(t[i]%1440),int(t[i+count-1]%1440)]
 return days
def write(dest,rows):
 with dest.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f)
  w.writerows(rows)
def analyze(label,save=True,archived=False):
 control=label.startswith('Prueba')
 p=LAB/'informes'/(label+'.htm')
 if archived or not p.exists():p=(DEST/'controles' if control else DEST)/'mt5'/(label+'.htm')
 if not p.exists():p=DEST/'v100'/'mt5'/(label+'.htm')
 cfg=configparser.ConfigParser()
 cfg.read(p.with_suffix('.ini'),encoding='utf-16')
 c=cfg['Tester']
 assert c['Symbol']=='USTEC' and c['Period']=='M1' and c['Report']==label
 assert c['Optimization']=='0' and c['UseCloud']=='0' and c['Currency']=='USD'
 rows=parse(p)
 fields={r[i].rstrip(':'):r[i+1] for r in rows[:50] for i in range(len(r)-1) if r[i].endswith(':')}
 expert=label if control else 'WS_Velas'
 assert fields['Experto']==expert and fields['Símbolo']=='USTEC' and fields['Divisa']=='USD'
 assert c['Expert']==expert+'.ex5'
 a,b=[dt.datetime.strptime(d,'%Y.%m.%d').date() for d in re.findall(r'[\d.]{10}',fields['Período'])]
 assert a.strftime('%Y.%m.%d')==c['FromDate'] and b.strftime('%Y.%m.%d')==c['ToDate']
 days=markets(a,b)
 deals=[r for r in rows if len(r)==13 and r[4] in ('in','out')]
 orders={r[1]:r for r in rows if len(r)==11 and r[2]=='USTEC'}
 assert len(deals)==2*int(fields['Total de operaciones ejecutadas']),len(deals)
 initial=num(fields['Depósito inicial'])
 assert initial==num(c['Deposit']) and c['Leverage']=='1:30' and c['UseLocal']=='1' and c['UseRemote']=='0'
 bal=initial
 book=[];calendar=collections.defaultdict(list); byslot=collections.Counter()
 for x,y in zip(deals[::2],deals[1::2]):
  assert x[4]=='in' and y[4]=='out' and x[3]!=y[3] and x[5]==y[5]
  assert x[0]<y[0] and (not book or x[0].replace('.','-')>=book[-1][1])
  o=orders[x[7]]
  assert o[10].startswith('WS')
  tag=o[10];slot=int(tag[2]);model=int(tag[4])
  t1=x[0].replace('.','-');t2=y[0].replace('.','-')
  d=t1[:10]
  assert d in days,d
  fees=num(x[8])+num(y[8]);swap=num(x[9])+num(y[9])
  pnl=fees+swap+num(x[10])+num(y[10])
  bal+=pnl
  assert abs(bal-num(y[11]))<Decimal('0.02'),(bal,y)
  vol=num(x[5])
  sl=num(o[6]);tp=num(o[7]);entry=num(x[6])
  direction=1 if x[3]=='buy' else -1
  assert direction*(entry-sl)>0 and direction*(tp-entry)>0
  reason='SL' if y[12].lower().startswith('sl') else ('TP' if y[12].lower().startswith('tp') else 'tiempo')
  book.append([t1,t2,slot,model,x[3],float(vol),float(entry),float(sl),float(tp),float(num(y[6])),reason,float(fees),float(swap),float(pnl),float(bal)])
  calendar[d].append(float(pnl));byslot[(d,slot)]+=1
 assert max(byslot.values(),default=0)<=1 and max(map(len,calendar.values()),default=0)<=2
 assert bal-initial==num(fields['Beneficio Neto']),(bal,fields['Beneficio Neto'])
 daily=[[d,*bars,len(calendar[d]),round(sum(calendar[d]),2)] for d,bars in days.items()]
 profits=np.array([r[13] for r in book])
 n=len(book)
 gross=sum(profits[profits>0]);loss=-sum(profits[profits<0])
 pf=gross/loss if loss else None
 if pf is not None:assert abs(pf-float(num(fields['Factor de Beneficio'])))<=0.0051
 v110=label.startswith(('WS_','Control_'))
 dest=(DEST/'controles' if control else DEST if v110 else DEST/'v100')/'auditoria'
 if save:
  dest.mkdir(exist_ok=True,parents=True)
  write(dest/(label+'_operaciones.csv'),[['entrada_servidor','salida_servidor','sesion','patron','sentido','lotes','precio','sl','tp','cierre','motivo','comision','swap','neto_usd','saldo_usd'],*book])
  write(dest/(label+'_dias.csv'),[['dia_servidor','barras_m1','primer_minuto','ultimo_minuto','entradas','neto_usd'],*daily])
 data=dict(label=label,version='control' if control else '1.10' if v110 else '1.00',mode=int(c['Model']),delay=int(c['ExecutionMode']),
  start=a.isoformat(),end=(b-dt.timedelta(days=1)).isoformat(),quality=fields['Calidad del historial'],
  bars=int(fields['Barras'].replace(' ','')),ticks=int(fields['Ticks'].replace(' ','')),
  equity_dd=fields['Reducción relativa de la equidad'],balance_dd=fields['Reducción relativa del balance'],
  deposit=float(initial),net=float(bal-initial),pf=round(pf,3) if pf is not None else None,operations=n,
  wins=int(sum(profits>0)),winrate=round(float(np.mean(profits>0))*100,2) if n else 0,
  days=len(days),covered=sum(r[4]>0 for r in daily),avg=round(n/len(days),4),
  empty=[r[0] for r in daily if r[4]==0],overnight=sum(x[0][:10]!=x[1][:10] for x in book),
  commission=round(sum(x[11] for x in book),2),swap=round(sum(x[12] for x in book),2),hash=hashlib.sha256(p.read_bytes()).hexdigest())
 print(label, data['net'],data['operations'],data['pf'],data['winrate'],data['equity_dd'],data['quality'],data['covered'],data['days'],'sin',data['empty'][:8],'overnight',data['overnight'],'costes',data['commission'],data['swap'])
 if data['bars']!=sum(r[1] for r in daily):print('Barras MT5',data['bars'],'barras calendario',sum(r[1] for r in daily))
 return data,book,daily

if __name__=='__main__':
 LAB.mkdir(exist_ok=True)
 for label in sys.argv[1:]:
  data,book,daily=analyze(label)
  (LAB/(label+'.json')).write_text(json.dumps(dict(**data,book=book,daily=daily),ensure_ascii=False),encoding='utf-8')
