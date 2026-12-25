"""Crea controles destinados exclusivamente al Probador. La instalación normal no se modifica."""
from pathlib import Path
import hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
CONTROLS={
    'Base':'Mismas reglas, compilación de control',
    'SinLocal':'Sin pivote, cuerpo ni confirmación local',
    'SinPO3':'Sin la opción de mecha PO3',
    'SinAsia':'Sin el giro asiático',
    'SinTarde':'Sin la entrada de tarde',
    'Apertura':'Solo de 09:31 a 10:29 de Nueva York',
}
def source(variant):
    assert variant in CONTROLS
    main=(ROOT/'WS_Velas.mq5').read_text(encoding='utf-8')
    core=(ROOT/'WSCore.mqh').read_text(encoding='utf-8')
    # Se conserva la implementación para contabilidad, SL, TP, presupuesto y margen.
    if variant=='SinLocal':
        x=core.index(' if(!v.Breaker(')
        y=core.index(' int entry=',x)
        core=core[:x]+' s.model=0;\n'+core[y:]
    elif variant=='SinPO3':
        x=core.index(' bool wick=')
        y=core.index(' s.model=',x)
        core=core[:x]+' if(!higher && !raid && !next)return false;\n'+core[y:]
    elif variant in ('SinAsia','SinTarde','Apertura'):
        reject={'SinAsia':'slot==0','SinTarde':'slot==3',
                'Apertura':'slot!=2 || minute%1440>=1050'}[variant]
        x=core.index(' if(v.d1.count<3')
        core=core[:x]+' if('+reject+')return false;\n'+core[x:]
    # Todos los controles fallan en OnInit fuera de MQL_TESTER, incluso con permiso manual.
    x=main.index(' if(!testing){')
    y=main.index(' if(!CheckSymbol()',x)
    main=main[:x]+' if(!testing)return INIT_FAILED;\n'+main[y:]
    main=main.replace('#include "WSCore.mqh"',core)
    main=main.replace('Velas WS | CRT, Power of Three y confirmacion M1','Control WS '+variant+' | Solo Probador')
    assert main.count('if(!testing)return INIT_FAILED;')==1
    assert (variant=='Base')==(core==(ROOT/'WSCore.mqh').read_text(encoding='utf8'))
    return main.encode('utf-8-sig')

def create(target):
    folder=Path(target).resolve()
    assert folder.name=='Experts' and folder.parent.name=='MQL5'
    home=folder.parent.parent
    assert (home/'terminal64.exe').exists() and (home/'Config/servers.dat').exists()
    assert (folder/'WS_Velas.ex5').read_bytes()==(ROOT/'WS_Velas.ex5').read_bytes()
    for name in CONTROLS:
        p=folder/('Prueba'+name+'.mq5')
        data=source(name)
        if p.exists():assert p.read_bytes()==data,p
        else:p.write_bytes(data)
        print(p.name,hashlib.sha256(data).hexdigest())
if __name__=='__main__':create(sys.argv[1])
