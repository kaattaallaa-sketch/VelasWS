from dataclasses import dataclass
@dataclass(frozen=True)
class Bar:
    t:int
    o:int
    h:int
    l:int
    c:int

def context(buy,sell):
    return 0 if buy==sell else 1 if buy else -1

def zone(side,opening,price):
    return side in (-1,1) and side*(price-opening)<0

def candidate(side,opening,reference,observed):
    if side not in (-1,1): return False
    if observed.t<=reference.t: return False
    return (observed.l<reference.l and observed.l<opening) if side==1 else (observed.h>reference.h and observed.h>opening)

def eligible(side,lower,opening,price,reference,observed):
    return side==lower and zone(side,opening,price) and candidate(side,opening,reference,observed)

if __name__=='__main__':
    r=Bar(1,110,120,100,115)
    b=Bar(2,110,115,95,105)
    s=Bar(2,110,125,105,115)
    assert eligible(1,1,110,105,r,b)
    assert eligible(-1,-1,110,115,r,s)
    assert not eligible(1,-1,110,105,r,b)
    assert not eligible(0,0,110,105,r,b)
    assert not eligible(1,1,110,111,r,b)
    assert not eligible(1,1,110,105,r,r)
    n=0
    for side in (-1,0,1):
        for lower in (-1,0,1):
            for price in range(90,131):
                for observed in (b,s,r):
                    ok=eligible(side,lower,110,price,r,observed)
                    if ok:
                        assert side==lower!=0
                        assert side*(price-110)<0
                        assert observed.t>r.t
                    n+=1
    print('6 scenarios passed; bounded combinations:',n)

