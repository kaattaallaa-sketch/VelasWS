"""Ablaciones reproducibles. Ninguna modifica el asesor de MT5."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=(root/'WSCore.mqh').read_text(encoding='utf-8')
p=src.index('bool Decide(')
end=src.rindex('#endif')
original=src[p:end].replace('bool Decide(','bool Control(')
fn=original
pos=fn.index(' if(!v.Breaker(')
to=fn.index(' int entry=',pos)
fn=fn[:pos]+' s.model=0;\n'+fn[to:]
driver=(root/'estudio/replica.cpp').read_text(encoding='utf-8')
driver=driver.replace('if(!Decide(','if(!Control(')
for name,body in {
 'control':fn,
 'sin_asia':original.replace(' if(slot==0){',' if(slot==0)return false;\n if(slot==0){'),
 'sin_po3':original.replace(' && !((slot==1 || slot==2) && wick)',''),
 'sin_tarde':original.replace(' if(slot==3){',' if(slot==3)return false;\n if(slot==3){')
}.items():
 assert body!=original
 (root/'lab').mkdir(exist_ok=True)
 f=driver.replace('#include "precios.h"','#include "../estudio/precios.h"\n'+body)
 (root/f'lab/{name}.cpp').write_text(f,encoding='utf-8')
