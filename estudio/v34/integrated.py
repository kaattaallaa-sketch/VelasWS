from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
import sys
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'v31'))
sys.path.insert(0,str(root/'v33'))
from crt_lifecycle import Range,direction
from alignment import Bar,eligible
from risk_plan import plan

def evaluate(ranges,lower,opening,entry,reference,observed,target,ratio=Fraction(3)):
    active=[r for r in ranges if r.update(observed.l,observed.h,observed.c)=='active']
    bias=direction(active)
    side={'buy':1,'sell':-1}.get(bias,0)
    if not eligible(side,lower,opening,entry,reference,observed): return None
    objectives=[r.high if side==1 else r.low for r in active]
    structural=min(objectives) if side==1 else max(objectives)
    return plan(side,entry,structural,target,ratio)

if __name__=='__main__':
    ref=Bar(1,110,120,100,115)
    obs=Bar(2,110,115,95,105)
    r=Range(90,130,1)
    assert evaluate([r],1,110,105,ref,obs,120).stop==100
    assert evaluate([r,Range(80,140,-1)],1,110,105,ref,obs,120) is None
    assert evaluate([r],-1,110,105,ref,obs,120) is None
    assert evaluate([r],1,110,105,ref,obs,135) is None
    assert evaluate([r],1,110,111,ref,obs,120) is None
    print('5 integrated scenarios passed')

