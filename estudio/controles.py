"""Compara intervenciones aisladas en el Probador con los mismos ticks que el EA.
Se contrastan diferencias diarias emparejadas, incluidas las jornadas sin operar.
"""
from pathlib import Path
import csv,hashlib,json
from auditar import ROOT,DEST,LAB,analyze,write
from variantes import source,CONTROLS
from metricas import bootstrap,pack_reports

OUT=DEST/'controles'
def records(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.reader(f))
def strings(rows):
    return [list(map(str,r)) for r in rows]

def controls(save=True):
    ref,base,calendar=analyze('WS_Reciente',save=False,archived=True)
    daily0=[r[-1] for r in calendar]
    native=records(DEST/'auditoria/WS_Reciente_operaciones.csv')
    assert native[1:]==strings(base)
    table=[['control','descripcion','beneficio_usd','factor','caida_relativa_equidad','operaciones',
            'dias_operados','dias_con_barras','dias_sin_operar','ganadoras_pct','neto_menos_base_usd',
            'media_diferencia_diaria_usd','p2_5_diferencia_diaria','p97_5_diferencia_diaria','sha256_htm','sha256_fuente']]
    gaps=[['control','dia_servidor']]
    series=[['dia_servidor','base_usd']+list(CONTROLS)]
    for day in calendar:series.append([day[0],day[-1]])
    ui=[]
    for name,title in CONTROLS.items():
        lab='Prueba'+name
        if save:pack_reports(lab)
        d,book,daily=analyze(lab,save=save,archived=True)
        for key in ('mode','delay','start','end','deposit','bars','ticks','days','commission','swap','overnight'):
            assert d[key]==ref[key],(lab,key,d[key],ref[key])
        assert [x[:4] for x in daily]==[x[:4] for x in calendar]
        assert all(0<=r[2]<=3 and 0<=r[3]<=4 for r in book)
        if name=='Base':assert book==base and daily==calendar and d['equity_dd']==ref['equity_dd']
        if name=='SinLocal':assert all(r[3]==0 for r in book)
        if name=='SinPO3':assert all(1<=r[3]<=3 for r in book)
        if name=='SinAsia':assert all(r[2]!=0 for r in book)
        if name=='SinTarde':assert all(r[2]!=3 for r in book)
        if name=='Apertura':assert all(r[2]==2 and '16:31'<=r[0][11:16]<'17:30' for r in book)
        diff=[round(x[-1]-y,2) for x,y in zip(daily,daily0)]
        delta=round(d['net']-ref['net'],2)
        assert delta==round(sum(diff),2)
        interval=bootstrap({'daily':[[x] for x in diff]})
        for i,row in enumerate(daily):series[i+1].append(row[-1])
        for gap in d['empty']:gaps.append([lab,gap])
        src=hashlib.sha256(source(name)).hexdigest()
        table.append([lab,title,d['net'],d['pf'],d['equity_dd'],d['operations'],d['covered'],d['days'],
                      len(d['empty']),d['winrate'],delta,round(delta/d['days'],4),*interval,d['hash'],src])
        ui.append(dict(label=lab,name=title,net=d['net'],pf=d['pf'],dd=d['equity_dd'],operations=d['operations'],
                       days=d['days'],covered=d['covered'],delta=delta,interval=interval,first=d['empty'][0] if d['empty'] else ''))
        if not save:
            assert records(OUT/'auditoria'/(lab+'_operaciones.csv'))[1:]==strings(book)
            assert records(OUT/'auditoria'/(lab+'_dias.csv'))[1:]==strings(daily)
            assert (OUT/'mt5'/(lab+'.set')).read_bytes()==(ROOT/'WS_Velas.set').read_bytes()
            assert all((OUT/'mt5'/(lab+end)).exists() for end in ('.png','-hst.png','-holding.png','-mfemae.png'))
            text=(OUT/'verificacion.txt').read_text(encoding='utf8')
            block=text.split('['+lab+']\n')[1].split('\n\n')[0]
            assert '0 errors, 0 warnings' in block and src in block and f"final balance {d['deposit']+d['net']:.2f} USD" in block
    for target,data in [('resumen',table),('sin_entrada',gaps),('diario',series)]:
        path=OUT/(target+'.csv')
        if save:write(path,data)
        else:assert records(path)==strings(data)
    if save:(LAB/'variantes.json').write_text(json.dumps(ui,ensure_ascii=False),encoding='utf8')
    return ui
if __name__=='__main__':controls()
