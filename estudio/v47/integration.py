from pathlib import Path
from itertools import product
def transition(p,v,c,d,a,o,r):
    if not v:return 6
    if c or (a and o):return 5
    if d:return 4
    if o:return 2
    if a:return (3 if r else 0) if p in (2,3,4) else 1
    return 0
def eligible(s,b,x,v,r,k,m):
    return v and k and m and b in (-1,1) and ((s==1 and x==b) or (s==2 and x==-b) or (s==3 and x==b and r))
n=0
for p,v,c,d,a,o,r in product(range(7),*[(False,True)]*6):
    s=transition(p,v,c,d,a,o,r)
    assert v or s==6
    assert not(v and (c or a and o)) or s==5
    assert s!=3 or r
    for b in (-1,1):
        for x in (-1,1):
            q=eligible(s,b,x,True,r,True,True)
            assert s in (1,2,3) or not q
            assert q==eligible(s,-b,-x,True,r,True,True)
            n+=1
# Full synthetic sequence, external events.
p=0
for v,c,d,a,o,r,expected in [(1,0,0,1,0,0,1),(1,0,0,0,1,0,2),(1,0,0,1,0,0,0),(1,0,0,1,0,1,1)]:
    p=transition(p,v,c,d,a,o,r)
    assert p==expected
print('integration checks',n,'PASS')
print('DEFECT: waiting state 0 loses pending reset memory; next aligned bar becomes continuation')

