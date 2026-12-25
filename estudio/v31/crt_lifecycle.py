from dataclasses import dataclass
@dataclass(frozen=True)
class Range:
    low:int
    high:int
    side:int
    def update(self, low, high, close):
        assert low <= close <= high
        if self.side == 1:
            return 'complete' if high >= self.high else 'invalid' if close < self.low else 'active'
        return 'complete' if low <= self.low else 'invalid' if close > self.high else 'active'

def direction(ranges):
    sides={r.side for r in ranges}
    return 'ambiguous' if len(sides)==2 else 'buy' if sides=={1} else 'sell' if sides=={-1} else 'none'

def test():
    r=Range(100,120,1)
    s=Range(100,120,-1)
    assert all(r.update(99,115,105)=='active' for _ in range(100))
    assert r.update(105,120,115)=='complete'
    assert r.update(95,115,99)=='invalid'
    assert r.update(95,115,100)=='active'
    assert s.update(100,125,110)=='complete'
    assert s.update(105,125,121)=='invalid'
    assert direction([r,s])=='ambiguous'
    assert direction([r])=='buy'
    assert direction([s])=='sell'
    assert direction([])=='none'
    n=0
    for side in (-1,1):
        for lo in range(95,126):
            for hi in range(lo,126):
                for c in range(lo,hi+1):
                    status=Range(100,120,side).update(lo,hi,c)
                    assert (status=='complete') == (hi>=120 if side==1 else lo<=100)
                    if status=='active':
                        assert (c>=100 and hi<120) if side==1 else (c<=120 and lo>100)
                    n+=1
    print('10 scenarios OK; exhaustive bounded transitions:',n)
if __name__=='__main__':test()

