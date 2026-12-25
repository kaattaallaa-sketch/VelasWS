"""Compara la réplica C++ y las ablaciones, sin sumar operaciones de ensayos solapados."""
from auditar import write, markets, LAB, DEST
import csv,datetime as dt
import numpy as np

def load(file):
    with (LAB/(file+'.csv')).open() as f:
        return [(dt.date(1970,1,1)+dt.timedelta(days=int(x['minute'])//1440),float(x['r'])) for x in csv.DictReader(f)]

def aggregate(x,a,b):
    sel=[(t,r) for t,r in x if a<=t<=b]
    days=set(t.isoformat() for t,r in sel)
    pnl=np.array([r for t,r in sel])
    losses=-sum(pnl[pnl<0])
    positive=sum(pnl[pnl>0])
    net=np.concatenate(([0.],pnl.cumsum()))
    dd=max(np.maximum.accumulate(net)-net)
    return [len(sel),len(days),round(pnl.sum(),2),round(positive/losses,3) if losses else None,round(dd,2),round(float(np.mean(pnl>0))*100,2)],days

def compare():
    table=[['modelo','inicio','fin','operaciones','dias_con_entrada','suma_R','PF_R','caida_R','porcentaje_positivas','dias_con_barras','dias_sin_operar']]
    details=[['modelo','dia_sin_entrada']]
    dates=markets(dt.date(2017,1,1),dt.date(2026,12,12))
    files={'v110':'Completa','v110control':'Sin pivote ni confirmación local','v110cost':'Coste y spread +0,50 cada uno','v110sin_asia':'Sin Asia','v110sin_po3':'Sin PO3','v110sin_tarde':'Sin continuación de tarde','pre':'Completa','precost':'Coste y spread +0,50 cada uno'}
    for key,label in files.items():
        marks=load(key)
        periods=[('2017-05-11','2018-12-31'),('2017-05-11','2017-12-31'),('2018-01-01','2018-12-31')] if key.startswith('pre') else [('2019-01-01','2026-12-11'),('2019-01-01','2023-12-31'),('2024-01-01','2026-12-11')]+[(str(y)+'-01-01',str(y)+'-12-31' if y<2026 else '2026-12-11') for y in range(2019,2027)]
        for idx,(start,end) in enumerate(periods):
            real={s for s in dates if start<=s<=end}
            row,traded=aggregate(marks,dt.date.fromisoformat(start),dt.date.fromisoformat(end))
            assert traded<=real
            table.append([label,start,end,*row,len(real),len(real-traded)])
            if idx==0:
                print(*table[-1])
                details.extend([label,s] for s in sorted(real-traded))
    DEST.mkdir(exist_ok=True)
    write(DEST/'controles_R.csv',table)
    write(DEST/'ausencias_controles.csv',details)

if __name__=='__main__':compare()
