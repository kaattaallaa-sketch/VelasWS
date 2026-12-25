from dataclasses import dataclass
from fractions import Fraction
@dataclass(frozen=True)
class Plan:
    side:int
    entry:int
    structural:int
    target:int
    stop:int

def plan(side,entry,structural,target,ratio=Fraction(3),min_risk=1):
    if side not in (-1,1) or ratio<=0 or min_risk<1: return None
    reward=side*(target-entry)
    if not 0<reward<=side*(structural-entry): return None
    risk=int(Fraction(reward)/ratio)
    if risk<min_risk: return None
    return Plan(side,entry,structural,target,entry-side*risk)

def test():
    n=accepted=0
    for side in (-1,0,1):
        for structural in range(90,111):
            for target in range(90,111):
                for ratio in (Fraction(2),Fraction(5,2),Fraction(3)):
                    p=plan(side,100,structural,target,ratio)
                    n+=1
                    if p:
                        accepted+=1
                        reward=side*(p.target-p.entry)
                        risk=side*(p.entry-p.stop)
                        assert 0<reward<=side*(p.structural-p.entry)
                        assert risk>=1 and reward>=ratio*risk
                        assert reward<ratio*(risk+1)
    print('Combinations:',n,'accepted:',accepted,'rejected:',n-accepted)
if __name__=='__main__':test()

