"""Construye Informe.html localmente. Los datos se incrustan para abrirlo sin conexión."""
import json,sys,capital,ejecucion,controles
from auditar import ROOT, LAB, DEST
from metricas import generate, LABELS, ADDED
from senales import reconstruct
TITLES={
 'WS_Fondo':'May 2017–16 dic 2026 · Ticks generados',
 'WS_Anterior':'May 2017–2018 · Control con ticks generados',
 'WS_2017_Ticks':'May–dic 2017 · Ticks generados',
 'WS_2018_Sim':'2018 · Ticks generados',
 'WS_Reciente_Sim':'2024–16 dic 2026 · Ticks generados',
 'WS_2017_TicksDia':'11 may 2017 · Ticks generados',
 'WS_Capital5000':'2026 · Depósito de 5.000 USD',
 'WS_Capital7500':'2026 · Depósito de 7.500 USD',
 'WS_Capital20000':'2026 · Depósito de 20.000 USD',
 'WS_Reciente':'2024–16 dic 2026 · Ticks reales',
 'WS_Reciente_150ms':'2024–16 dic 2026 · Retardo de 150 ms',
 'WS_Reciente_1s':'2024–16 dic 2026 · Retardo de 1 s',
 'WS_Reciente_5s':'2024–16 dic 2026 · Retardo de 5 s',
 'WS_Reciente_M1':'2024–16 dic 2026 · OHLC M1',
 'WS_Anual':'2026 hasta 16 dic · Ticks reales',
 'WS_Largo':'2018–16 dic 2026 · OHLC M1',
 'WS_Posterior':'15–16 dic 2026 · Tras fijar el EA',
 'WS_Posterior_150ms':'15–16 dic 2026 · Retardo de 150 ms',
 'WS_Posterior_1s':'15–16 dic 2026 · Retardo de 1 s',
 'WS_Extendido':'2024–14 dic 2026 · Ticks reales',
 'WS_Continuo':'2018–14 dic 2026 · OHLC M1',
 'WS_2026_diciembre':'2026 hasta 14 dic · Ticks reales',
 'WS_Ticks':'2024–11 dic 2026 · Ticks reales',
 'WS_Retardo':'2024–11 dic 2026 · Retardo de 150 ms',
 'WS_UnSegundo':'2024–11 dic 2026 · Retardo de 1 s',
 'WS_2024_2025':'2024–2025 · Ticks reales',
 'WS_2026':'2026 hasta 11 dic · Ticks reales',
 'WS_2026_Retardo':'2026 hasta 11 dic · Retardo de 150 ms',
 'WS_Historico':'2019–11 dic 2026 · OHLC M1',
 'Control_2018':'2018 · Control anterior · OHLC M1',
 'WS_Diciembre':'14 dic 2026 · Sesión adicional',
 'Reserva_2026':'v1.00 · Reserva inicial 2026',
 'Reserva_retardo':'v1.00 · Reserva 2026 · 150 ms',
 'Conjunto_ticks':'v1.00 · 2024–11 dic 2026',
 'Validacion_ticks':'v1.00 · 2024–2025 · Ticks reales',
 'Completo_M1':'v1.00 · 2019–11 dic 2026 · OHLC M1',
 'Desarrollo_M1':'v1.00 · 2019–2023 · OHLC M1',
 'Validacion_M1':'v1.00 · 2024–2025 · OHLC M1'}
def encode(obj):
    return json.dumps(obj,separators=(',',':'),ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')

def make(cached=False):
    if cached:
        data=[json.loads((LAB/(label+'.json')).read_text(encoding='utf-8')) for label in LABELS]
        fichas=json.loads((LAB/'fichas.json').read_text(encoding='utf-8'))
        control=json.loads((LAB/'variantes.json').read_text(encoding='utf-8'))
    else:
        data=generate()
        fichas=reconstruct(data)
        control=controles.controls()
    _,gaps=capital.match(data)
    fills=ejecucion.impact(data)
    for d in data:
        d['gaps']=gaps.get(d['label'],{})
        d['title']=TITLES[d['label']]
        d['profile']=d['label'] in ADDED
        d['daily']=[[day[0],day[4],day[5]] for day in d['daily']]
        if d['version']=='1.10':
            assert all(row[0][:16] in fichas for row in d['book'])
    template=(ROOT/'estudio'/'plantilla.html').read_text(encoding='utf-8')
    result=template.replace('/*__SCENARIOS__*/',encode(data)).replace('/*__CONTEXTS__*/',encode(fichas))
    result=result.replace('/*__TESTS__*/',encode(control)).replace('/*__FILLS__*/',encode(fills))
    (ROOT/'Informe.html').write_text(result,encoding='utf-8')
    print('Informe.html',len(result),'caracteres,',len(data),'pruebas y',len(fichas),'señales')
if __name__=='__main__':make('--rapido' in sys.argv)
