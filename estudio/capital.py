"""Contrasta el presupuesto para el lote mínimo con el saldo real de cada ensayo.
La referencia de tiempos y distancias es la simulación WS_Anual sin retraso.
"""
from collections import defaultdict
from decimal import Decimal as D
from auditar import DEST,LAB,write
import json

NAMES=['WS_Capital5000','WS_Capital7500','WS_Anual','WS_Capital20000']
COLUMNS=['prueba','deposito_usd','dia_servidor','saldo_al_inicio_usd','presupuesto_usd',
         'entradas_referencia','entradas_prueba','mismo_minuto','primera_entrada_prueba',
         'referencia_menor_coste','distancia_sl','coste_lote_minimo_usd',
         'patrimonio_para_esa_senal_usd','diferencia_saldo_usd','estado']
def byday(d):
    result=defaultdict(list)
    for r in d['book']:result[r[0][:10]].append(r)
    return result
def distance(r):
    return abs(D(str(r[6]))-D(str(r[7])))
def match(data,save=True):
    # Las compras y ventas de USTEC de este contrato valen 1 USD por punto y lote.
    spec=json.loads((DEST/'verificacion/contrato.json').read_text(encoding='utf8'))
    assert spec['trade_contract_size']==1 and spec['currency_profit']=='USD'
    assert spec['volume_step']==spec['volume_min']==.1
    risk=D('.004')
    step=D('.1')
    reserve=D('1')
    runs={d['label']:d for d in data}
    base=runs['WS_Anual']
    reference=byday(base)
    output=[COLUMNS]
    cases={}
    for name in NAMES:
        d=runs[name]
        assert d['delay']==0 and d['mode']==4 and d['commission']==d['swap']==d['overnight']==0
        assert [x[0] for x in d['daily']]==list(reference)
        b=D(str(d['deposit']))
        rows=byday(d)
        skipped={}
        for day in reference:
            bal=b
            initial=bal*risk
            possible=reference[day]
            cheapest=min(possible,key=distance)
            cost=(distance(cheapest)+reserve)*step
            threshold=cost/risk
            margin=bal-threshold
            entries=rows[day]
            same=0
            for r in entries:
                # Reconstrucción exacta a precio de ejecución. En estos escenarios
                # no se observó volumen inferior al que permite el riesgo.
                vol=(b*risk//((distance(r)+reserve)*step))*step
                assert vol==D(str(r[5])),(name,day,vol,r[5])
                same+=any(q[0]==r[0] for q in possible)
                b+=D(str(r[13]))
                assert b==D(str(r[14]))
            if not entries:
                assert margin<0,(name,day,margin)
                skipped[day]=[cheapest[0][11:16],float(bal),float(initial),float(cost),float(distance(cheapest))]
                status='ninguna referencia cabe al inicio del dia'
            elif same!=len(entries):status='otra hora de entrada'
            elif len(entries)<len(possible):status='menos entradas'
            else:status='mismos minutos'
            output.append([name,int(d['deposit']),day,round(bal,2),round(initial,5),len(possible),len(entries),same,
                entries[0][0][11:16] if entries else '',cheapest[0][11:16],round(distance(cheapest),2),
                round(cost,3),round(threshold,2),round(margin,2),status])
        assert list(skipped)==d['empty']
        assert b==D(str(d['net']))+D(str(d['deposit']))
        cases[name]=skipped
    if save:write(DEST/'capital_diario.csv',output)
    return output,cases

if __name__=='__main__':
    data=[json.loads((LAB/(label+'.json')).read_text(encoding='utf8')) for label in NAMES]
    rows,cases=match(data)
    print(len(rows)-1,'jornadas comprobadas entre las cuatro pruebas.')
    for k,v in cases.items():print(k,len(v),'jornadas sin entrada.')
