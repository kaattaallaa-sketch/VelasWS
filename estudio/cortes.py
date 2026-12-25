"""Compara el historial ya publicado con el que vuelve a calcular MT5 al ampliar fechas.
No modifica parámetros. Compara los campos de los libros y separa el tramo añadido.
"""
from pathlib import Path
import csv, hashlib, zipfile
from auditar import ROOT,DEST,write
PAIRS=[('WS_Extendido','WS_Reciente'),('WS_2026_diciembre','WS_Anual'),('WS_Continuo','WS_Largo'),
       ('WS_Retardo','WS_Reciente_150ms'),('WS_UnSegundo','WS_Reciente_1s')]
OLD_ZIP='8A3D43C4129F7C0DE74EB777FDA6F3B83A347B6AA9CA169347F254CA80DBEE37'
def load(label):
    f=DEST/'auditoria'/(label+'_operaciones.csv')
    with f.open(encoding='utf-8-sig') as file:return list(csv.DictReader(file))
def ident(r):
    return r['entrada_servidor'][:16],r['sesion'],r['patron'],r['sentido']
def test(old,new):
    a=load(old);b=load(new)
    assert a and b
    last=a[-1]['entrada_servidor'][:10]
    previous=[r for r in b if r['entrada_servidor'][:10]<=last]
    following=[r for r in b if r['entrada_servidor'][:10]>last]
    times={ident(r):r for r in previous}
    assert len(times)==len(previous)
    same=sum(ident(r) in times for r in a)
    exact=sum(times.get(ident(r))==r for r in a)
    fills=[k for k in a[0] if k not in ('swap','neto_usd','saldo_usd')]
    executed=sum(all(times.get(ident(r),{}).get(k)==r[k] for k in fills) for r in a)
    swapcount=sum(r['swap']!=times[ident(r)]['swap'] for r in a if ident(r) in times)
    diff=round(sum(float(r['swap']) for r in previous)-sum(float(r['swap']) for r in a),2)
    delta=round(sum(float(r['neto_usd']) for r in previous)-sum(float(r['neto_usd']) for r in a),2)
    assert len(previous)==len(a)==same==executed and delta==diff,(old,new,executed,diff,delta)
    after=[r for r in following if r['entrada_servidor'][:10]>'2026-12-14']
    assert [ident(r) for r in after]==[ident(r) for r in load('WS_Posterior')]
    check=round(sum(float(r['neto_usd']) for r in after),2)
    return [old,new,last,len(a),len(previous),same,executed,exact,swapcount,diff,delta,len(after),check]
def compare(save=True):
    path=ROOT/'archivo'/'VelasWS_20261215.zip'
    if path.exists():
        assert hashlib.sha256(path.read_bytes()).hexdigest().upper()==OLD_ZIP
        with zipfile.ZipFile(path) as z:
            for n in ['WS_Velas.ex5','WSCore.mqh','WS_Velas.mq5','WS_Velas.set']:
                assert z.read('VelasWS/'+n)==(ROOT/n).read_bytes()
            for old,_ in PAIRS:
                for rel in ['mt5/'+old+'.htm','auditoria/'+old+'_operaciones.csv']:
                    assert z.read('VelasWS/resultados/'+rel)==(DEST/rel).read_bytes()
        print('Código, ejecutable, parámetros y libros anteriores idénticos al ZIP del 15 de diciembre.')
    rows=[['prueba_inicial','prueba_ampliada','ultima_fecha_inicial','operaciones_iniciales','operaciones_hasta_corte','misma_senal','misma_ejecucion','filas_identicas','cambios_swap','diferencia_swap_usd','diferencia_neto_usd_hasta_corte','operaciones_15_y_16','neto_15_y_16_usd']]
    for old,new in PAIRS:
        rows.append(test(old,new))
        print(*rows[-1])
    if save:write(DEST/'comparacion_cortes.csv',rows)
    return rows
if __name__=='__main__':compare()
