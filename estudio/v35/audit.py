from pathlib import Path
import numpy as np
from collections import Counter
root=Path(__file__).resolve().parents[2]
def aggregate(a,size):
    buckets=a[:,0].astype('int64')//size
    starts=np.r_[0,np.flatnonzero(np.diff(buckets))+1]
    ends=np.r_[starts[1:]-1,len(a)-1]
    return np.column_stack((buckets[starts]*size,a[starts,1],np.maximum.reduceat(a[:,2],starts),np.minimum.reduceat(a[:,3],starts),a[ends,4]))
def audit(b):
    active=[]; stats=Counter()
    for i,(_,o,h,l,c) in enumerate(b):
        kept=[]
        for lo,hi,side,born in active:
            if (h>=hi if side==1 else l<=lo):
                stats['completed']+=1
                if i-born>1: stats['completed_later']+=1
            elif (c<lo if side==1 else c>hi): stats['invalidated']+=1
            else: kept.append((lo,hi,side,born))
        active=kept
        if i:
            _,_,ph,pl,_=b[i-1]
            if pl<c<ph:
                if l<pl and h<ph: active.append((pl,ph,1,i));stats['activated']+=1
                elif h>ph and l>pl: active.append((pl,ph,-1,i));stats['activated']+=1
        sides={r[2] for r in active}
        stats['bars']+=1
        if sides: stats['active_bars']+=1
        if len(sides)==2: stats['ambiguous']+=1
        if any(i-r[3]>1 for r in active): stats['persistent']+=1
        if active and all(i-r[3]>1 for r in active): stats['only_persistent']+=1
    stats['remaining']=len(active)
    assert stats['activated']==stats['completed']+stats['invalidated']+stats['remaining']
    return dict(stats)
if __name__=='__main__':
    files=[root/'lab'/'USTEC'/f'{y}.npy' for y in range(2017,2027)]
    a=np.concatenate([np.load(f) for f in files])
    assert np.all(np.diff(a[:,0].astype('int64'))>0)
    assert np.all(a[:,3]<=np.minimum(a[:,1],a[:,4])) and np.all(a[:,2]>=np.maximum(a[:,1],a[:,4]))
    print('M1 rows:',len(a),flush=True)
    for size in (60,180,240,1440):
        b=aggregate(a,size)
        print(size,audit(b),flush=True)

