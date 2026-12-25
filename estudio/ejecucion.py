"""Comparación emparejada de ejecuciones sin cambiar reglas, calendario ni depósito."""
import json,csv
import numpy as np
from auditar import LAB,DEST,write
from metricas import bootstrap

NAMES={'WS_Reciente':'Ticks sin demora','WS_Reciente_150ms':'Ticks con 150 ms',
       'WS_Reciente_1s':'Ticks con 1 s','WS_Reciente_5s':'Ticks con 5 s','WS_Reciente_M1':'OHLC M1'}
def impact(data,save=True):
    runs={r['label']:r for r in data}
    base=runs['WS_Reciente']
    head=['prueba','ejecucion','misma_senal','mismo_precio_entrada','mismos_sl_tp','mismo_motivo_salida',
          'mismo_volumen','riesgo_superior_0_40_pct','riesgo_nominal_max_pct','objetivo_inferior_1R',
          'diferencia_media_entrada_adversa_pts','percentil_95_entrada_adversa_pts','diferencia_neto_usd',
          'efecto_entrada_usd','efecto_salida_usd','efecto_lotes_usd','residual_redondeo_usd',
          'p2_5_diferencia_diaria','p97_5_diferencia_diaria']
    result=[head]
    detail=[['prueba','entrada_servidor','sentido','variacion_adversa_entrada_pts','variacion_favorable_salida_pts',
             'lotes_sin_demora','lotes_prueba','riesgo_al_stop_pct','objetivo_en_R','diferencia_neto_usd']]
    for name,title in NAMES.items():
        d=runs[name]
        assert [x[0] for x in d['daily']]==[x[0] for x in base['daily']]
        assert d['deposit']==base['deposit'] and d['operations']==base['operations']
        assert d['commission']==d['swap']==d['overnight']==0
        diff=[round(x[-1]-y[-1],2) for x,y in zip(d['daily'],base['daily'])]
        delta=round(d['net']-base['net'],2)
        assert delta==round(sum(diff),2)
        limits=bootstrap({'daily':[[x] for x in diff]})
        paid=[];risks=[];room=[]
        entry=exit_price=size=0
        equal=stops=reason=vol=0
        for ref,row in zip(base['book'],d['book']):
            assert ref[0][:16]==row[0][:16] and ref[2:5]==row[2:5]
            sign=1 if ref[4]=='buy' else -1
            disagree=sign*(row[6]-ref[6])
            better=sign*(row[9]-ref[9])
            paid.append(disagree)
            risk=abs(row[6]-row[7])*row[5]*100/(row[14]-row[13])
            ratio=abs(row[8]-row[6])/abs(row[6]-row[7])
            risks.append(risk);room.append(ratio)
            equal+=ref[6]==row[6]
            stops+=ref[7:9]==row[7:9]
            reason+=ref[10]==row[10]
            vol+=ref[5]==row[5]
            entry-=disagree*ref[5]
            exit_price+=better*ref[5]
            size+=sign*(row[9]-row[6])*(row[5]-ref[5])
            if name!='WS_Reciente':
                detail.append([name,row[0],row[4],round(disagree,2),round(better,2),ref[5],row[5],
                               round(risk,6),round(ratio,5),round(row[13]-ref[13],2)])
        residual=delta-entry-exit_price-size
        assert abs(residual)<=.0101*len(paid)
        result.append([name,title,len(paid),equal,stops,reason,vol,sum(q>.4000001 for q in risks),
                       round(max(risks),5),sum(q<.999999 for q in room),round(float(np.mean(paid)),4),
                       round(float(np.quantile(paid,.95)),4),delta,round(entry,4),round(exit_price,4),
                       round(size,4),round(residual,4),*limits])
    for filename,rows in [('ejecucion',result),('ejecucion_detalle',detail)]:
        path=DEST/(filename+'.csv')
        if save:write(path,rows)
        else:
            with path.open(encoding='utf-8-sig',newline='') as f:
                assert list(csv.reader(f))==[list(map(str,r)) for r in rows],filename
    return [dict(zip(head,row)) for row in result[1:]]

if __name__=='__main__':
    data=[json.loads((LAB/(label+'.json')).read_text(encoding='utf8')) for label in NAMES]
    for x in impact(data):print(x['prueba'],x['diferencia_neto_usd'],x['riesgo_superior_0_40_pct'])
