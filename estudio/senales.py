"""Reconstrucción independiente del contexto visual. No importa ni llama al código del EA.
Las comprobaciones de señal usan SOLAMENTE barras con minuto menor que el de entrada.
El gráfico se prepara después y permite revelar por separado la evolución posterior.
"""
import base64, datetime as dt, json, zlib
from pathlib import Path
import numpy as np
from auditar import ROOT, LAB, DEST, write

EPOCH=dt.datetime(1970,1,1)
COLS=['minuto_servidor','sesion','patron','sentido','minuto_pivote','nivel_pivote','cierre_m1_anterior',
      'cierre_confirmacion','marco','extremo_referencia','extremo_barrido','nivel_opuesto','apertura_h3',
      'ancla_direccion','confirmacion_asia','extremo_h1','max_d1_previo','min_d1_previo','apertura_d1_actual']
def stamp(x):
    return int((dt.datetime.fromisoformat(x)-EPOCH).total_seconds()//60)
def as_date(m):
    return (EPOCH+dt.timedelta(minutes=int(m))).strftime('%Y-%m-%d %H:%M')
def bars():
    paths=sorted((LAB/'USTEC').glob('*.npy'))
    p=np.concatenate([np.load(x,allow_pickle=False) for x in paths])
    assert p.dtype==np.int32 and p.shape[1]==6
    assert (np.diff(p[:,0])>0).all()
    assert ((p[:,2]>=p[:,[1,3,4]].max(axis=1)) & (p[:,3]<=p[:,[1,2,4]].min(axis=1))).all()
    return p

def frames(history,size,count=3,with_times=False):
    # Tres bloques consecutivos con cotización, respetando fines de semana y huecos.
    t=history[:,0]
    end=len(t)
    res=[]
    origin=60 if size==180 else 0
    for _ in range(count):
        if not end:break
        start=((int(t[end-1])-origin)//size)*size+origin
        i=t.searchsorted(start)
        x=history[i:end]
        prices=(int(x[0,1]),int(x[:,2].max()),int(x[:,3].min()),int(x[-1,4]))
        res.append([start,*[v/100 for v in prices]] if with_times else prices)
        end=i
    return res

def explain(p,ts,t,slot,model,side):
    i=ts.searchsorted(t)
    assert p[i,0]==t
    # Nunca se incluye el minuto t en history.
    h=p[max(0,i-4600):i]
    assert h[-1,0]==t-1
    long=side=='buy'
    k,other,d=(1,2,1) if long else (2,1,-1)
    f={key:frames(h,size) for key,size in [('M5',5),('M15',15),('H1',60),('H3',180),('H4',240),('D1',1440)]}
    close=int(h[-1,4])
    prev=int(h[-2,4])
    assert (close-int(h[-1,1]))*d>0
    peak=h[:,k+1]*d
    j=next(j for j in range(len(h)-2,0,-1) if peak[j]>=peak[j-1] and peak[j]>peak[j+1])
    level=int(h[j,k+1])
    peak_time=int(h[j,0])
    assert 2<=t-peak_time<=31 and prev*d<=level*d<close*d
    def swept(r,s):
        return r[2]<s[3]<r[1] and d*(s[other]-r[other])<0 and d*(r[k]-s[k])>0
    def rev(tf):
        a,b=f[tf][:2]
        return swept(b,a)
    def third(tf):
        if len(f[tf])<3:return False
        a,b,c=f[tf]
        return swept(c,b) and (a[other]-b[other])*d>0 and (c[k]-a[k])*d>0
    def wick(tf):
        a=f[tf][0]
        return (a[other]-a[0])*d<0
    rules=[(1,rev,['H1','H3','H4']),(2,rev,['M15','M5']),(3,third,['M5','M15','H1'])]
    if slot in (1,2):rules.append((4,wick,['H1','M15']))
    found,tf=next((m,key) for m,test,candidates in rules for key in candidates if test(key))
    assert found==model,(t,found,model)
    a,b=f[tf][:2]
    if model==4:ref,raid,goal=a[0],a[other],None
    elif model==3:ref,raid,goal=f[tf][2][other],b[other],f[tf][2][k]
    else:ref,raid,goal=b[other],a[other],b[k]
    today,yday=f['D1'][:2]
    h3=f['H3'][0][0]
    minute=t%1440
    asia=''
    if slot==0:
        assert 300<=minute<390 and long and yday[3]<yday[0]
        asia=next(key+kind for key in ['H1','H3','H4','D1'] for test,kind in [(rev,' CRT'),(third,' 3ª')] if test(key))
        anchor=yday[3]
    elif slot==1:
        assert 600<=minute<690 and (close>=today[0])==long
        anchor=today[0]
    elif slot==2:
        assert 991<=minute<1050 or 1081<=minute<1110
        anchor=h3 if minute>=1081 else int(h[h[:,0].searchsorted(t-minute+990),1])
        assert (close-anchor)*d>0 and (close-h3)*d>0
    else:
        assert slot==3 and 1260<=minute<1320
        anchor=(today[1]+today[2])//2
        assert (close-anchor)*d>0 and (close-h3)*d>0
    return [t,slot,model,side,peak_time,level,prev,close,tf,ref,raid,goal,h3,anchor,asia,
            f['H1'][0][other],yday[1],yday[2],today[0]]

def compact(p,ts,t,end):
    # Reutiliza en todos los ensayos las mismas velas bid de la exportación.
    # Cada fila contiene las diferencias de minuto, apertura, máximo, mínimo y cierre.
    idx=int(ts.searchsorted(t))
    last=ts.searchsorted(end,side='right')
    a=p[idx-36:last,:5]
    assert len(a)>36 and a[36,0]==t
    delta=np.diff(a,axis=0,prepend=np.zeros((1,5),dtype='<i4')).astype('<i4',copy=False)
    return base64.b64encode(zlib.compress(delta.tobytes(),6)).decode('ascii')

def reconstruct(data):
    p=bars()
    ts=np.ascontiguousarray(p[:,0],dtype=np.int64)
    requests={}
    for d in data:
        if d['version']!='1.10':continue
        for r in d['book']:
            t=stamp(r[0]); end=stamp(r[1])
            if t in requests:
                arg,prior=requests[t]
                assert arg==r[2:5]
                end=max(end,prior)
            requests[t]=r[2:5],end
    res={}
    export=[COLS]
    for t,(arg,end) in sorted(requests.items()):
        row=explain(p,ts,t,*arg)
        label=as_date(t)
        cols=[as_date(value) if i in (0,4) else (value/100 if i in (5,6,7,9,10,11,12,13,15,16,17,18) and value is not None else value) for i,value in enumerate(row)]
        export.append(cols)
        size={'M5':5,'M15':15,'H1':60,'H3':180,'H4':240}[cols[8]]
        i=int(ts.searchsorted(t))
        context=frames(p[max(i-4600,0):i],size,8,True)[::-1]
        assert context[-1][0]<t and context[-1][-1]==cols[7]
        k=3 if row[3]=='buy' else 2
        assert context[-2 if row[2]==3 else -1][k]==cols[10]
        assert cols[9]==(context[-1][1] if row[2]==4 else context[-3 if row[2]==3 else -2][k])
        res[label]={'x':cols[4:],'higher':context,'candles':compact(p,ts,t,end)}
    write(DEST/'senales.csv',export)
    (LAB/'fichas.json').write_text(json.dumps(res,separators=(',',':'),ensure_ascii=False),encoding='utf-8')
    print(len(res),'señales distintas verificadas con velas cerradas')
    return res

if __name__=='__main__':
    import sys
    reconstruct([json.loads((LAB/(label+'.json')).read_text(encoding='utf8')) for label in sys.argv[1:]])
