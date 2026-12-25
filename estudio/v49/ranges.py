from dataclasses import dataclass
from itertools import product
@dataclass(frozen=True)
class Range:
    id:int
    side:int
    lo:int
    hi:int
    born:int
def event(r,l,h,c):
    done=h>=r.hi if r.side==1 else l<=r.lo
    invalid=c<r.lo if r.side==1 else c>r.hi
    return 5 if done and invalid else 2 if done else 3 if invalid else 1
def update(ranges,last,t,l,h,c):
    if t<=last or not l<=c<=h:raise ValueError("invalid observation")
    if len({r.id for r in ranges})!=len(ranges):raise ValueError("duplicate identity")
    if any(r.born>=t or r.lo>=r.hi or r.side not in (-1,1) for r in ranges):raise ValueError("invalid reference")
    events={r.id:event(r,l,h,c) for r in ranges}
    active=tuple(r for r in ranges if events[r.id]==1)
    unresolved=tuple(r for r in ranges if events[r.id]==5)
    sides={r.side for r in active}
    context=5 if unresolved or len(sides)>1 else next(iter(sides),0)
    return active,unresolved,events,context
a=Range(1,1,100,120,0)
b=Range(2,1,90,130,0)
x=update((a,b),0,1,95,110,97)
assert x[2]=={1:3,2:1} and x[3]==1
x=update((a,b),0,1,95,125,97)
assert x[2]=={1:5,2:1} and x[3]==5
n=0
for l,h,c in product(range(85,136,5),repeat=3):
    if not l<=c<=h:continue
    x=update((a,b),0,1,l,h,c)
    y=update((b,a),0,1,l,h,c)
    assert x[2:]==y[2:]
    assert set(x[0])==set(y[0])
    assert set(x[1])==set(y[1])
    assert len(x[0])+len(x[1])+sum(v in (2,3) for v in x[2].values())==2
    n+=1
print("independent range invalidation PASS")
print("ambiguous terminal event PASS")
print("order independence and conservation",n,"PASS")
