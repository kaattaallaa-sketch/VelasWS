from itertools import product
def prefer(state,bias,a,b,av,bv,an,bn):
    if state not in (1,2,3) or bias not in (-1,1):return 0
    wanted=-bias if state==2 else bias
    x=av and a==wanted and (state!=3 or an)
    y=bv and b==wanted and (state!=3 or bn)
    return 1 if x and not y else 2 if y and not x else 0
n=0; counts=[0,0,0]
for state,bias,a,b,av,bv,an,bn in product(range(7),(-1,0,1),(-1,0,1),(-1,0,1),(False,True),(False,True),(False,True),(False,True)):
    r=prefer(state,bias,a,b,av,bv,an,bn)
    assert r!=1 or av
    assert r!=2 or bv
    assert av or bv or r==0
    assert state not in (4,5,6) or r==0
    assert prefer(state,bias,b,a,bv,av,bn,an)==({0:0,1:2,2:1}[r])
    assert prefer(state,-bias,-a,-b,av,bv,an,bn)==r
    if r:
        assert (a if r==1 else b)==(-bias if state==2 else bias)
        assert state!=3 or (an if r==1 else bn)
    n+=1;counts[r]+=1
print('cases',n,'outcomes',counts,'PASS')

