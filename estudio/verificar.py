"""Verificación local de la entrega. Solo lee archivos, no utiliza una cuenta ni inicia MT5."""
from pathlib import Path
import math,csv,datetime as dt,hashlib,html,json,re,sys,zlib,base64,os
import numpy as np
from auditar import ROOT,DEST,LAB,parse,num
from metricas import CURRENT,PREVIOUS,LABELS,ADDED,CAPITAL,SIMULATED,MODE
from cortes import compare
import capital,ejecucion,controles

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def table(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def minute(s):
    return int((dt.datetime.fromisoformat(s)-dt.datetime(1970,1,1)).total_seconds()//60)
def expect(ok,msg):
    if not ok:raise RuntimeError('Fallo de comprobación en '+str(msg))

def verify():
    if '--huellas' in sys.argv:
        manifest=(ROOT/'SHA256.txt').read_text(encoding='utf8').splitlines()
        names=set()
        for line in manifest:
            checksum,filename=line.split('  ',1)
            path=(ROOT/filename).resolve()
            expect(path.is_relative_to(ROOT) and path not in names and path.is_file(),filename)
            expect(sha(path)==checksum.upper(),'huella de '+filename)
            names.add(path)
        print(len(names),'archivos contrastados con el manifiesto SHA-256.')
    protocol=(ROOT/'estudio/protocolo.md').read_text(encoding='utf-8')
    for base in (ROOT,ROOT/'estudio/v100'):
        for name in ('WS_Velas.mq5','WSCore.mqh','WS_Velas.ex5'):
            expect(sha(base/name) in protocol,base/name)
    expect('Permiso=0||' in (ROOT/'WS_Velas.set').read_text(encoding='utf-16'),'ajustes')
    code=(ROOT/'WS_Velas.mq5').read_text(encoding='utf-8')
    expect('input PermisoWS Permiso=SOLO_PROBADOR;' in code and 'MQL_TESTER' in code and 'PERMITIR_DEMO' in code,'bloqueo del EA')
    expect('0 errors, 0 warnings' in (DEST/'verificacion/MetaEditor.txt').read_text(encoding='utf-8'),'compilación')
    expect('81 OK' in (DEST/'verificacion/pruebas.txt').read_text(encoding='utf-8'),'pruebas')
    report=(ROOT/'Informe.html').read_text(encoding='utf-8')
    runs=json.loads(re.search(r'^const runs=(.*);$',report,re.M)[1])
    trials=json.loads(re.search(r'^const trials=(.*);$',report,re.M)[1])
    fills=json.loads(re.search(r'^const fills=(.*);$',report,re.M)[1])
    chart=json.loads(re.search(r'^const charts=(.*);$',report,re.M)[1])
    expect([r['label'] for r in runs]==LABELS,'pruebas del visor')
    sessions=table(DEST/'calendario.csv')
    summary={r['prueba']:r for r in table(DEST/'resumen.csv')}
    signals={r['minuto_servidor']:r for r in table(DEST/'senales.csv')}
    expected_keys={r[0][:16] for d in runs if d['version']=='1.10' for r in d['book']}
    expect(set(signals)==set(chart)==expected_keys,'registro de señales')
    consecutive=next(d['book'] for d in runs if d['label']=='WS_Largo')
    expect(len(consecutive)==3875,'periodo largo')
    diag=(DEST/'verificacion/Probador.txt').read_text(encoding='utf-8')
    for info in runs:
        label=info['label']
        root=DEST if label in CURRENT else DEST/'v100'
        original=root/'mt5'/(label+'.htm')
        summaryrow=summary[label]
        expect(sha(original)==info['hash'].upper()==summaryrow['sha256_htm'].upper(),label+' HTML')
        if label in ADDED:expect(sha(original.with_suffix('.set'))==sha(ROOT/'WS_Velas.set'),label+' SET')
        expect(float(summaryrow['neto_usd'])==info['net'],label+' neto')
        expect(summaryrow['modelo']==MODE[info['mode']],label+' modo de modelado')
        block=diag.split('['+label+']',1)[1].split('\n\n')[0]
        expect(f"final balance {info['deposit']+info['net']:.2f} USD" in block,label+' saldo')
        if info['delay']:expect('execution delay '+str(info['delay'])+' milliseconds' in block,label+' retraso')
        if label in SIMULATED:expect(info['mode']==0 and 'every tick generating' in block,label+' ticks generados')
        raw=parse(original)
        deals=[x for x in raw if len(x)==13 and x[4] in ('in','out')]
        orders={x[1]:x for x in raw if len(x)==11 and x[2]=='USTEC'}
        calendar=table(root/'auditoria'/(label+'_dias.csv'))
        book=table(root/'auditoria'/(label+'_operaciones.csv'))
        expect(len(book)==info['operations']==len(info['book'])==len(deals)//2,label+' libro')
        expected=[r['dia_servidor'] for r in sessions if info['start']<=r['dia_servidor']<=info['end']]
        expect([r['dia_servidor'] for r in calendar]==expected,label+' calendario')
        missing=[x['dia_servidor'] for x in calendar if int(x['entradas'])==0]
        expect(len(expected)==info['days']==info['covered']+len(missing) and missing==info['empty'],label+' cobertura')
        if label not in CAPITAL:expect(not missing,label+' falta entrada diaria')
        expected_capital=int(label.removeprefix('WS_Capital')) if label in CAPITAL else 10000
        expect(expected_capital==info['deposit']==float(summaryrow['deposito_usd']),label+' capital')
        expect(sum(int(x['barras_m1']) for x in calendar)==info['bars'],label+' barras')
        byday={day:[] for day in expected}
        bal=info['deposit']
        for i,(r,b) in enumerate(zip(info['book'],book)):
            a,z=deals[2*i:2*i+2]
            o=orders[a[7]]
            expect(a[4]=='in' and z[4]=='out' and a[3]!=z[3] and a[5]==z[5],label+' emparejamiento')
            expect(a[0].replace('.','-')==b['entrada_servidor']==r[0] and z[0].replace('.','-')==b['salida_servidor']==r[1],label+' tiempos')
            expect(a[3]==b['sentido']==r[4] and o[10]=='WS'+str(r[2])+'-'+str(r[3]),label+' dirección')
            expect([float(num(v)) for v in (a[5],a[6],o[6],o[7],z[6])]==r[5:10],label+' precios')
            expect(all(float(b[k])==r[j] for j,k in [(2,'sesion'),(3,'patron'),(5,'lotes'),(6,'precio'),(7,'sl'),(8,'tp'),(9,'cierre'),(11,'comision'),(12,'swap'),(13,'neto_usd'),(14,'saldo_usd')]),label+' CSV')
            expect(b['motivo']==r[10],label+' salida')
            net=sum(num(v) for v in [*a[8:11],*z[8:11]])
            bal=round(bal+float(net),2)
            expect(float(net)==r[13] and bal==r[14]==float(num(z[11])),label+' conciliación')
            byday[r[0][:10]].append(r[13])
            if label in CURRENT:
                key=r[0][:16]
                c=signals[key]
                expect([int(c['sesion']),int(c['patron']),c['sentido']]==r[2:5],key)
                expect(minute(c['minuto_pivote'])+2<=minute(key),key)
                expect(1<=abs(r[8]-r[6])/abs(r[6]-r[7])+.00001<=2.0001 or info['delay']>0,key)
        expect(round(bal-info['deposit'],2)==info['net'],label+' beneficio')
        for v,(t,n,p) in zip(calendar,info['daily']):
            expect(t==v['dia_servidor'] and 0<=n==len(byday[t])==int(v['entradas'])<=2,t)
            expect(round(sum(byday[t]),2)==p==float(v['neto_usd']),label+' neto diario '+t)
    print(len(runs),'informes MT5 conciliados con el visor, CSV, saldos y diarios')
    for k,obj in chart.items():
        p=np.frombuffer(zlib.decompress(base64.b64decode(obj['candles'])),dtype='<i4').reshape(-1,5).cumsum(axis=0)
        expect(np.all(np.diff(p[:,0])>0) and p[36,0]==minute(k) and p[35,0]==minute(k)-1,k)
        x=obj['x']
        expect(np.isclose(p[35,4]/100,x[3]) and np.isclose(p[34,4]/100,x[2]),k)
        expect(minute(x[0])<p[35,0] and x[0]==signals[k]['minuto_pivote'],k)
        expect(len(obj['higher'])==8 and obj['higher'][-1][-1]==x[3] and obj['higher'][-1][0]<minute(k),k)
        direction=1 if signals[k]['sentido']=='buy' else -1
        expect(direction*x[2]<=direction*x[1]<direction*x[3],k+' cruce')
    print(len(signals),'señales verificadas con contexto y minuto anterior')
    comparison=compare(save=False)
    detail,gaps=capital.match(runs,save=False)
    for r in runs:expect(r['gaps']==gaps.get(r['label'],{}),r['label']+' presupuesto mínimo')
    with (DEST/'capital_diario.csv').open(encoding='utf-8-sig',newline='') as f:
        expect(list(csv.reader(f))==[[str(q) for q in row] for row in detail],'capital diario')
    print(len(detail)-1,'jornadas contrastadas entre los cuatro depósitos y',sum(len(q) for q in gaps.values()),'ausencias con el lote mínimo fuera de presupuesto')
    expect(ejecucion.impact(runs,save=False)==fills,'impacto de la ejecución')
    expect(controles.controls(save=False)==trials,'controles de MT5')
    print(len(trials),'controles independientes del Probador verificados')
    with (DEST/'comparacion_cortes.csv').open(encoding='utf-8-sig',newline='') as f:
        expect(list(csv.reader(f))==[[str(q) for q in row] for row in comparison],'contraste de cortes')
    for f in [ROOT/'LEEME.md',ROOT/'METODO.md',ROOT/'estudio/LEEME.md',ROOT/'estudio/protocolo.md']:
        for link in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf-8')):
            if '://' not in link:expect((f.parent/link.split('#')[0]).exists(),link)
    if (LAB/'USTEC/2017.npy').exists():
        for ln in (DEST/'verificacion/barras.sha256').read_text(encoding='utf-8').splitlines():
            h,n=ln.split()
            expect(sha(LAB/'USTEC'/n)==h.upper(),n)
        print('Barras locales coincidentes con las huellas SHA-256')
    print('Huellas del EA, bloqueos de entrada, enlaces y resultados correctos')

if __name__=='__main__':verify()
