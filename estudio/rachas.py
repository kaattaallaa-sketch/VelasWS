"""Rendimientos de ventanas históricas solapadas y tiempo de recuperación del saldo diario."""
from auditar import DEST,write
import numpy as np

def stretch(d):
    dates=[d0 for d0,*_ in d['daily']]
    b=np.r_[d['deposit'],d['deposit']+np.cumsum(np.array([round(v[-1]*100) for v in d['daily']],dtype=np.int64))/100.]
    last=0
    underwater=0
    first=lastday=None
    for i in range(1,len(b)):
        if b[i]>=b[last]:
            last=i
        elif i-last>underwater:
            underwater=i-last
            first=dates[last]
            lastday=dates[i-1]
    result=[]
    for n in (20,60,120,252):
        if len(dates)<n:continue
        pct=(b[n:]/b[:-n]-1)*100
        k=int(pct.argmin())
        result.append(dict(window=n,total=len(pct),positive=int((pct>0).sum()),freq=round(float(np.mean(pct>0)*100),2),
            worst=round(float(pct.min()),3),start=dates[k],end=dates[k+n-1],median=round(float(np.median(pct)),3),
            best=round(float(pct.max()),3)))
    return dict(underwater=underwater,first_low=first,last_low=lastday,rolling=result)

def save(data):
    a=[['prueba','version','sesiones_por_ventana','ventanas','positivas','porcentaje_positivas','peor_pct','inicio_peor','fin_peor','mediana_pct','mejor_pct']]
    for d in data:
        for x in d['rolling']:a.append([d['label'],d['version'],x['window'],x['total'],x['positive'],x['freq'],x['worst'],x['start'],x['end'],x['median'],x['best']])
    write(DEST/'ventanas.csv',a)
