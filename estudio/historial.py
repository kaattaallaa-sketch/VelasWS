"""Exportación local de precios M1 de un terminal MT5 ya conectado, sin operaciones."""
from pathlib import Path
import os,sys,datetime as dt,json,time
import MetaTrader5 as mt
import numpy as np

LAB=Path(__file__).resolve().parents[1]/'lab'
TERMINAL=Path(os.environ.get('WS_MT5',str(Path(os.environ['LOCALAPPDATA'])/'WS_Velas_MT5_Lab'/'terminal64.exe')))
def utc(y,m=1,d=1):return dt.datetime(y,m,d,tzinfo=dt.timezone.utc)
def export(sym):
    dest=LAB/sym
    dest.mkdir(exist_ok=True,parents=True)
    if not mt.symbol_select(sym, True):print(sym,'no existe');return
    info=mt.symbol_info(sym)
    meta={k:v for k,v in info._asdict().items() if k in ('digits','point','trade_contract_size','trade_tick_size','volume_min','volume_max','volume_step','currency_profit','trade_stops_level','description','trade_tick_value','currency_margin')}
    (dest/'spec.json').write_text(json.dumps(meta,indent=2))
    print(sym,meta,flush=True)
    for y in range(2026,2016,-1):
        f=dest/f'{y}.npy'
        if f.exists():continue
        end=utc(2026,12,12) if y==2026 else utc(y+1)
        for i in range(3):
            arr=mt.copy_rates_range(sym,mt.TIMEFRAME_M1,utc(y),end-dt.timedelta(seconds=1))
            if arr is not None and len(arr)>0:break
            print(sym,y,i,mt.last_error(),flush=True)
            time.sleep(1)
        if arr is None or not len(arr):break
        print(sym,y,len(arr),dt.datetime.fromtimestamp(arr[0]['time'],dt.timezone.utc),dt.datetime.fromtimestamp(arr[-1]['time'],dt.timezone.utc),'spread en precio',np.quantile(arr['spread'],[.1,.5,.9])*info.point,flush=True)
        out=np.empty((len(arr),6),'i4')
        out[:,0]=arr['time']//60
        for i,x in enumerate(('open','high','low','close'),1):out[:,i]=np.rint(arr[x]/info.point).astype('i4')
        out[:,5]=arr['spread']
        np.save(f,out)
        del out,arr
    for label,first,end in [('extra',14,15),('post',15,17)]:
        f=dest/(label+'.npy')
        if f.exists():continue
        arr=mt.copy_rates_range(sym,mt.TIMEFRAME_M1,utc(2026,12,first),utc(2026,12,end)-dt.timedelta(seconds=1))
        if arr is not None and len(arr)>0:
            np.save(f,np.column_stack([arr['time']//60,*[np.rint(arr[x]/info.point) for x in ('open','high','low','close')],arr['spread']]).astype('i4'))
if __name__=='__main__':
    if not TERMINAL.is_file() or not (TERMINAL.parent/'Config'/'servers.dat').is_file():
        raise SystemExit('Configura WS_MT5 con la ruta completa de terminal64.exe en una copia portátil conectada en modo inversor.')
    if not mt.initialize(str(TERMINAL),portable=True,timeout=120000):raise RuntimeError(mt.last_error())
    try:
        if Path(mt.terminal_info().data_path)!=TERMINAL.parent or not mt.terminal_info().connected:
            raise SystemExit('Se requiere una copia portátil conectada.')
        if mt.account_info().trade_allowed or mt.terminal_info().trade_allowed:
            raise SystemExit('Se requiere acceso de solo lectura y trading automático desactivado.')
        export('USTEC')
    finally:mt.shutdown()
