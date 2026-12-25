"""Reconciliación de libros, costes adicionales y remuestreo por jornadas."""
import numpy as np
import datetime as dt, json, shutil, itertools, re, hashlib, csv
from auditar import ROOT, LAB, DEST, analyze, markets, write
from senales import stamp
import rachas
CAPITAL=['WS_Capital5000','WS_Capital7500','WS_Capital20000']
SIMULATED=['WS_Fondo','WS_Anterior','WS_2017_Ticks','WS_2018_Sim','WS_Reciente_Sim','WS_2017_TicksDia']
ADDED=['WS_Reciente','WS_Reciente_150ms','WS_Reciente_1s','WS_Reciente_5s','WS_Anual','WS_Reciente_M1','WS_Largo','WS_Posterior','WS_Posterior_150ms','WS_Posterior_1s']+CAPITAL+SIMULATED
MODE={4:'ticks reales',1:'OHLC M1',0:'ticks generados M1'}
CURRENT=ADDED+['WS_Extendido','WS_Ticks','WS_Retardo','WS_UnSegundo','WS_2024_2025','WS_2026_diciembre','WS_2026','WS_2026_Retardo','WS_Continuo','WS_Historico','Control_2018','WS_Diciembre']
PREVIOUS=['Reserva_2026','Reserva_retardo','Conjunto_ticks','Validacion_ticks','Completo_M1','Desarrollo_M1','Validacion_M1']
LABELS=CURRENT+PREVIOUS
def pack_reports(label):
    src=LAB/'informes'
    dst=(DEST/'controles' if label.startswith('Prueba') else DEST if label in CURRENT else DEST/'v100')/'mt5'
    dst.mkdir(exist_ok=True,parents=True)
    for tail in ['.htm','.ini','.png','-hst.png','-holding.png','-mfemae.png']:
        f=label+tail
        if not (dst/f).exists():shutil.copyfile(src/f,dst/f)
        if (src/f).exists():assert (dst/f).read_bytes()==(src/f).read_bytes()
    text=(dst/(label+'.htm')).read_text(encoding='utf-16')
    if label in ADDED or label.startswith('Prueba'):
        config=(dst/(label+'.ini')).read_text(encoding='utf-16')
        assert 'ExpertParameters='+label+'.set' in config
        path=dst/(label+'.set')
        if not path.exists():shutil.copyfile(ROOT/'WS_Velas.set',path)
        assert path.read_bytes()==(ROOT/'WS_Velas.set').read_bytes()
    assert all(x in text for x in ('Permiso=0','RiesgoPorcentaje=0.4','ReservaLote=1.0','MargenMaxPorcentaje=50.0'))
    assert not re.search('login|password|contrase.a|investor|\\\\Users\\\\',text+(dst/(label+'.ini')).read_text(encoding='utf-16'),re.I)
    for x in re.findall(r'<img.*?src="(.*?)"',text,re.I):assert (dst/x).is_file()
def stats(trades):
    x=np.array([r[13] for r in trades])
    losses=-x[x<0].sum()
    return [len(x),round(float(x.sum()),2),round(float(x[x>0].sum()/losses),3) if losses else None,
            round(float(np.mean(x>0))*100,2) if len(x) else None]
def bootstrap(d,k=5,n=20000):
    # Bloques consecutivos circulares de jornadas. Se conserva el P/L nominal del libro.
    y=np.array([q[-1] for q in d['daily']])
    if len(y)<2*k:return [None,None]
    rng=np.random.default_rng(180110)
    a=np.concatenate((y,y[:k]))
    s=np.concatenate(([0.],a.cumsum()))
    c,r=divmod(len(y),k)
    out=[]
    for _ in range(n//500):
        start=rng.integers(len(y),size=(500,c))
        z=(s[start+k]-s[start]).sum(axis=1)
        if r:
            j=rng.integers(len(y),size=500)
            z+=s[j+r]-s[j]
        out.extend(z/len(y))
    return np.quantile(out,[0.025,0.975]).round(4).tolist()
def extra(d):
    x=d['book']
    daily=d['daily']
    pnls=[r[13] for r in x]
    lots=round(sum(r[5] for r in x),3)
    cal=sorted(row[-1] for row in daily)
    trades_by_month={}
    for r in daily:trades_by_month.setdefault(r[0][:7],[]).append(r[-1])
    monthly=[round(sum(v),2) for v in trades_by_month.values()]
    posmonths=sum(v>0 for v in monthly)
    seq=max((len(list(grp)) for flag,grp in itertools.groupby(pnls,key=lambda p:p<0) if flag),default=0)
    risk=max(abs(r[6]-r[7])*r[5]/(r[14]-r[13])*100 for r in x)
    return dict(lots=lots,breakeven=round(d['net']/lots,3),daymean=round(d['net']/len(daily),4),
        expectancy=round(d['net']/len(x),4),interval=bootstrap(d),positive_months=posmonths,months=len(monthly),
        worstmonth=min(monthly),worstday=cal[0],bestday=cal[-1],minus5=round(sum(cal[:-5]),2) if len(cal)>5 else None,
        byside=[stats([r for r in x if r[4]==side]) for side in ['buy','sell']],
        minus_july=round(sum(v[13] for v in x if v[0][:10]!='2025-07-30'),2),
        streak=seq,worst=min(pnls),best=max(pnls),maxrisk=round(risk,4),
        kept=d['days']-sum(r[4]==2 for r in daily)-len(d['empty']),twice=sum(r[4]==2 for r in daily))
def parity(d):
    older=d['label'] in ('WS_Anterior','WS_2017_Ticks','WS_2018_Sim')
    p=LAB/('pre.csv' if older else 'v110.csv')
    if not p.exists() or (not older and d['label'] not in ['WS_Historico','WS_2026','WS_Ticks']):return None
    with p.open() as csvf:
        rows={int(r['minute']):r for r in csv.DictReader(csvf)}
    same=entries=levels=0
    for v in d['book']:
        q=rows.get(stamp(v[0]))
        if not q:continue
        if int(q['side'])!=(1 if v[4]=='buy' else -1) or [int(q['session']),int(q['model'])]!=v[2:4]:continue
        same+=1
        entries+=round(v[6]*100)==int(q['entry'])
        levels+=[round(v[i]*100) for i in [7,8]]==[int(q['stop']),int(q['target'])]
    return [d['label'],len(d['book']),same,entries,levels]

def generate():
    data=[]
    summary=[['prueba','version','inicio','fin_inclusivo','modelo','retraso_ms','deposito_usd','neto_usd','rendimiento_pct','pf','dd_rel_equidad','operaciones','ganadoras_pct','dias_operados','dias_con_barras','entradas_por_dia','dias_con_una','dias_con_dos','overnight','comision','swap','barras','ticks','calidad_MT5','sha256_htm']]
    annual=[['prueba','version','año','dias_operados','dias_con_barras','operaciones','neto_usd','pf','ganadoras_pct','saldo_inicial','saldo_final','rentabilidad_pct']]
    stress=[['prueba','version','usd_por_dia','p2_5_media_diaria','p97_5_media_diaria','usd_por_entrada','peor_dia','peor_operacion','racha_perdedora','meses_positivos','meses','neto_sin_5_mejores_dias','lotes','coste_equilibrio_por_lote','extra_1','extra_2','extra_3','extra_5','riesgo_nominal_max_pct']]
    match=[['prueba','entradas_MT5','minuto_sesion_patron_lado_iguales','tambien_precio_igual','tambien_SL_TP_iguales']]
    LAB.mkdir(exist_ok=True)
    DEST.mkdir(exist_ok=True)
    dates=markets(dt.date(2017,1,1),dt.date(2026,12,17))
    assert len(dates)>2500
    write(DEST/'calendario.csv',[['dia_servidor','barras_m1','primer_minuto','ultimo_minuto'],*[[d,*v] for d,v in dates.items()]])
    for label in LABELS:
        pack_reports(label)
        d,book,daily=analyze(label)
        d.update(book=book,daily=daily)
        d.update(extra(d))
        d.update(rachas.stretch(d))
        assert d['bars']==sum(x[1] for x in daily),label
        assert d['operations']==sum(x[4] for x in daily)
        assert abs(sum(x[-1] for x in daily)-d['net'])<0.005
        assert d['days']==d['covered']+len(d['empty'])
        x=parity(d)
        if x:match.append(x)
        prefix=[label,d['version']]
        summary.append(prefix+[d['start'],d['end'],MODE[d['mode']],d['delay'],d['deposit'],d['net'],round(d['net']*100/d['deposit'],4),d['pf'],d['equity_dd'],d['operations'],d['winrate'],d['covered'],d['days'],d['avg'],d['kept'],d['twice'],d['overnight'],d['commission'],d['swap'],d['bars'],d['ticks'],d['quality'],d['hash']])
        stress.append(prefix+[d['daymean'],*d['interval'],d['expectancy'],d['worstday'],d['worst'],d['streak'],d['positive_months'],d['months'],d['minus5'],d['lots'],d['breakeven'],*[round(d['net']-d['lots']*i,2) for i in [1,2,3,5]],d['maxrisk']])
        bal=d['deposit']
        for year in sorted(set(r[0][:4] for r in daily)):
            days=[r for r in daily if r[0].startswith(year)]
            trades=[r for r in book if r[0].startswith(year)]
            n,v,p,w=stats(trades)
            annual.append(prefix+[year,sum(r[4]>0 for r in days),len(days),n,v,p,w,bal,round(bal+v,2),round(v/bal*100,4)])
            bal=round(bal+v,2)
        assert abs(bal-d['deposit']-d['net'])<0.01
        data.append(d)
        (LAB/(label+'.json')).write_text(json.dumps(d,ensure_ascii=False),encoding='utf-8')
    for f,rows in [('resumen',summary),('anual',annual),('sensibilidad',stress),('coincidencias',match)]:
        if len(rows)>1:write(DEST/(f+'.csv'),rows)
    rachas.save(data)
    import cortes
    cortes.compare()
    return data

if __name__=='__main__':generate()
