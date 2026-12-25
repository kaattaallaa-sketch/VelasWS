from dataclasses import dataclass
from itertools import product
@dataclass(frozen=True)
class Bar:
    t:int
    h:int
    l:int
    c:int
def genealogy(bars,side):
    if side not in (-1,1):raise ValueError("side")
    live=[]
    parents={}
    last=None
    for b in bars:
        if not b.l<=b.c<=b.h or last is not None and b.t<=last:raise ValueError("bar")
        price=b.l if side==1 else -b.h
        swept=[(t,p) for t,p in live if price<p]
        parents[b.t]=tuple(t for t,p in swept)
        live=[(t,p) for t,p in live if price>=p]
        live.append((b.t,price))
        last=b.t
    return parents
def roots(graph,t):
    return {t} if not graph[t] else set().union(*(roots(graph,p) for p in graph[t]))
bars=[Bar(1,120,100,110),Bar(2,118,105,112),Bar(3,119,98,108),Bar(4,117,96,109)]
g=genealogy(bars,1)
assert g=={1:(),2:(),3:(1,2),4:(3,)}
assert roots(g,4)=={1,2}
n=0
for lows in product(range(4),repeat=6):
    bs=[Bar(i,5,l,4) for i,l in enumerate(lows)]
    mirror=[Bar(b.t,-b.l,-b.h,-b.c) for b in bs]
    g=genealogy(bs,1)
    assert g==genealogy(mirror,-1)
    for t,ps in g.items():
        assert all(p<t and lows[t]<lows[p] for p in ps)
        assert all(r<=t for r in roots(g,t))
    for k in range(1,len(bs)):
        assert genealogy(bs[:k],1)=={t:ps for t,ps in g.items() if t<k}
    n+=1
print('genealogy example PASS')
print('symmetry, chronology, prefix causality',n,'PASS')
