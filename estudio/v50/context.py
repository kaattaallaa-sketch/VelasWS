from itertools import product
# Context and execution are distinct roles, not absolute timeframe ranks.
def classify(context,local,renewed,pending):
    if context==5 or local==5:return 5
    if context not in (-1,1) or local not in (-1,1):return 0
    if context!=local:return 2
    if pending:return 3 if renewed else 0
    return 1
def target(side,entry,structural,intermediate,state):
    if side not in (-1,1) or state not in (1,2,3):return None
    if side*(structural-entry)<=0:return None
    if state==2:
        if intermediate is None or not 0<side*(intermediate-entry)<=side*(structural-entry):return None
        return intermediate
    return structural
n=0
for a,b,r,p in product((-1,0,1,5),(-1,0,1,5),(False,True),(False,True)):
    s=classify(a,b,r,p)
    assert s==classify(-a if a!=5 else 5,-b if b!=5 else 5,r,p)
    if a in (-1,1) and b==-a:assert s==2
    if 5 in (a,b):assert s==5
    n+=1
m=0
for side,e,t,i,s in product((-1,1),range(5),range(5),[None,*range(5)],range(7)):
    x=target(side,e,t,i,s)
    y=target(-side,-e,-t,None if i is None else -i,s)
    assert x== (None if y is None else -y)
    if x is not None:
        assert 0<side*(x-e)<=side*(t-e)
        if s==2:assert x==i
    m+=1
print('context combinations',n,'PASS')
print('target combinations',m,'PASS')
