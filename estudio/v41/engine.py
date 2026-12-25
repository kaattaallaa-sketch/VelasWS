from dataclasses import dataclass
@dataclass(frozen=True)
class Range:
    t:int
    lo:int
    hi:int
    side:int
    tf:int

class Engine:
    def __init__(self):
        self.active=[]
        self.history=[]
        self.last=-1
        self.state=0
        self.bias=0
    def step(self,t,o,h,l,c):
        if t<=self.last or not l<=min(o,c)<=max(o,c)<=h:
            raise ValueError('invalid or nonchronological bar')
        events=[]; kept=[]
        for r in self.active:
            done=h>=r.hi if r.side==1 else l<=r.lo
            invalid=c<r.lo if r.side==1 else c>r.hi
            if done or invalid: events.append((r,'ambiguous_terminal' if done and invalid else 'complete' if done else 'invalid'))
            else: kept.append(r)
        self.active=kept
        # Discover all unswept references, not just adjacent candles.
        for rt,rh,rl in self.history:
            if rl<c<rh:
                if l<rl and h<rh:self.active.append(Range(rt,rl,rh,1,1))
                elif h>rh and l>rl:self.active.append(Range(rt,rl,rh,-1,1))
        self.history=[(rt,rh,rl) for rt,rh,rl in self.history if l>=rl and h<=rh]
        self.history.append((t,h,l))
        self.last=t
        sides={r.side for r in self.active}
        local=next(iter(sides)) if len(sides)==1 else 0
        old=self.bias
        if len(sides)>1 or any(e=='ambiguous_terminal' for _,e in events):self.state=5
        elif any(r.side==old and e=='invalid' for r,e in events):self.state=6;self.bias=0
        elif any(r.side==old and e=='complete' for r,e in events):self.state=4;self.bias=0
        elif local and not old:self.bias=local;self.state=1
        elif local and local!=old:self.state=2
        elif local==old and old:self.state=3 if self.state in (2,3) else 1
        else:self.state=0
        return self.state,events

if __name__=='__main__':
    e=Engine()
    e.step(1,110,130,90,110)
    e.step(2,110,120,100,115)
    state,_=e.step(3,110,115,85,105)
    assert state==1 and len(e.active)==2
    state,_=e.step(4,105,114,95,108)
    assert len(e.active)==2
    state,events=e.step(5,108,131,101,125)
    assert state==4 and len(events)==2
    assert not e.active
    try:e.step(5,108,131,101,125)
    except ValueError:pass
    else:raise AssertionError('duplicate accepted')
    print('nonadjacent discovery, persistence, completion, duplicate rejection: PASS')

