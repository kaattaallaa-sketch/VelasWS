from pathlib import Path
import numpy as np
import pandas as pd
from collections import Counter
root=Path(__file__).resolve().parents[2]
a=np.concatenate([np.load(root/'lab'/'USTEC'/f'{y}.npy') for y in range(2017,2027)])
signals=pd.read_csv(root/'resultados'/'senales.csv')
ops=pd.read_csv(root/'resultados'/'auditoria'/'WS_Largo_operaciones.csv')
signals['minute']=pd.to_datetime(signals.minuto_servidor).to_numpy(dtype='datetime64[s]').astype('int64')//60
ops['minute']=pd.to_datetime(ops.entrada_servidor).to_numpy(dtype='datetime64[s]').astype('int64')//60
print('duplicate operation keys',ops.duplicated(['minute','sentido'],keep=False).sum()); print('duplicate signal keys',signals.duplicated(['minute','sentido'],keep=False).sum()); ops=ops.groupby(['minute','sentido'],as_index=False).neto_usd.sum(); signals=signals.drop_duplicates(['minute','sentido'])
s=signals.merge(ops[['minute','sentido','neto_usd']],on=['minute','sentido'],how='left')
def snapshots(size,offset):
    buckets=(a[:,0].astype('int64')-offset)//size
    starts=np.r_[0,np.flatnonzero(np.diff(buckets))+1]
    ends=np.r_[starts[1:]-1,len(a)-1]
    bars=np.column_stack((buckets[starts]*size+offset,np.maximum.reduceat(a[:,2],starts),np.minimum.reduceat(a[:,3],starts),a[ends,4]))
    active=[]; out=[]
    for i,(t,h,l,c) in enumerate(bars):
        active=[r for r in active if not ((h>=r[1] or c<r[0]) if r[2]==1 else (l<=r[0] or c>r[1]))]
        if i:
            _,ph,pl,_=bars[i-1]
            if pl<c<ph:
                if l<pl and h<ph: active.append((pl,ph,1,i))
                elif h>ph and l>pl: active.append((pl,ph,-1,i))
        sides={r[2] for r in active}
        out.append((2 if len(sides)==2 else next(iter(sides),0),int(bool(active) and all(i-r[3]>1 for r in active))))
    return bars[:,0]+size,np.array(out)
for size,offset in [(60,0),(180,60),(240,0),(1440,0)]:
    times,states=snapshots(size,offset)
    idx=np.searchsorted(times,s.minute.to_numpy(),side='right')-1
    covered=(idx>=0)&(s.minute.to_numpy()<=a[-1,0]+1)
    side=np.where(s.sentido=='buy',1,-1)
    values=states[np.maximum(idx,0),0]
    label=np.select([~covered,values==2,values==0,values==side],['uncovered','ambiguous','neutral','aligned'],default='opposed')
    s[f'context_{size}']=label
    s[f'persistent_{size}']=np.where(covered,states[np.maximum(idx,0),1],0)
    print(size,s.groupby(f'context_{size}').neto_usd.agg(['size','count','sum','mean']).round(2).to_string(),flush=True)
print('signals',len(s),'matched pnl',s.neto_usd.notna().sum(),'duplicates',s.duplicated(['minute','sentido']).sum())
s.to_csv(Path(__file__).with_name('signal_context.csv'),index=False)

