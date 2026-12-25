"""Prueba de integración del informe sin navegación externa. Requiere Playwright y Chromium."""
from pathlib import Path
import os,sys,datetime as dt
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
LAB=ROOT/'lab'
LAB.mkdir(exist_ok=True)
def browser_path():
    for path in [os.getenv('WS_CHROMIUM'),r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe',r'C:\Program Files\Google\Chrome\Application\chrome.exe',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']:
        if path and Path(path).exists():return path
def size(page,w,h):
    page.set_viewport_size(dict(width=w,height=h))
    page.wait_for_timeout(240)
    extra=page.evaluate('document.documentElement.scrollWidth-innerWidth')
    assert extra<=1,(w,extra)
def test(quick=False):
    with sync_playwright() as a:
        b=a.chromium.launch(executable_path=browser_path(),headless=True,args=['--disable-background-networking'])
        page=b.new_page(viewport={'width':1420,'height':970},reduced_motion='reduce',locale='es-ES')
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
        page.goto((ROOT/'Informe.html').as_uri())
        print('Errores de JS',errors)
        assert not errors
        page.wait_for_selector('#price-plot svg',timeout=6500)
        page.screenshot(path=str(LAB/'escritorio.png'))
        page.locator('.explorer').screenshot(path=str(LAB/'operacion.png'))
        page.locator('.riskgrid').screenshot(path=str(LAB/'riesgo.png'))
        print('Inicio',page.locator('#metrics').inner_text().replace('\n',' | '))
        print('Operación',page.locator('#trade-title').inner_text(),page.locator('#price-caption').inner_text())
        for w in [1024,768,390,320]:
            size(page,w,866)
            if w==390:
                page.evaluate('window.scrollTo(0,0)')
                page.screenshot(path=str(LAB/'movil.png'))
                page.locator('.explorer').screenshot(path=str(LAB/'movil-operacion.png'))
        size(page,1420,970)
        page.set_default_timeout(4500)
        page.locator('#price-mode [data-view=context]').click()
        page.wait_for_selector('#price-plot svg')
        assert page.locator('#price-plot svg rect').count()==9
        assert 'oculto' in page.locator('#pnl').inner_text()
        page.locator('.explorer').screenshot(path=str(LAB/'contexto.png'))
        page.locator('#price-mode [data-view=before]').click()
        page.wait_for_selector('#price-plot svg')
        assert page.locator('#price-plot svg rect').count()==36
        assert 'oculto' in page.locator('#pnl').inner_text()
        page.locator('.explorer').screenshot(path=str(LAB/'antes.png'))
        page.locator('#price-mode [data-view=after]').click()
        page.locator('#next').click()
        assert '2 /' in page.locator('#counter').inner_text()
        page.locator('#prev').click()
        page.select_option('#sign','-1')
        assert page.locator('#pnl').get_attribute('class')=='minus'
        page.select_option('#model','4')
        page.select_option('#slot','0')
        assert page.locator('#missing').is_visible()
        page.click('#reset')
        page.fill('#date','2025-07-30')
        page.locator('#date').dispatch_event('change')
        assert '30/07/2025' in page.locator('#trade-title').inner_text()
        page.click('#chart-mode [data-type=dip]')
        page.press('#balance-plot','Home')
        page.press('#balance-plot','ArrowRight')
        assert page.locator('#balance-plot').get_attribute('aria-valuenow')=='2'
        page.press('#balance-plot','Enter')
        page.click('#chart-mode [data-type=daily]')
        page.click('#chart-mode [data-type=balance]')
        page.click('#follow button')
        assert page.locator('#scenario').input_value()=='WS_Posterior'
        assert '15/12/2026' in page.locator('#trade-title').inner_text()
        assert '12,25' in page.locator('#metrics').inner_text()
        assert page.locator('#rolling-card').is_hidden()
        assert page.locator('#capital-table tr').count()==4
        page.locator('#capital-card').screenshot(path=str(LAB/'capital.png'))
        page.click('#capital-table button[data-run=WS_Capital5000]')
        assert page.locator('#scenario').input_value()=='WS_Capital5000'
        assert '125 / 249' in page.locator('#metrics').inner_text()
        assert '124' in page.locator('#warning').inner_text()
        assert page.locator('#file-list a[href$=".set"]').count()==1
        page.click('#warning button')
        assert page.locator('#date').input_value()=='2026-01-05'
        assert 'no abrió' in page.locator('#missing-text').inner_text()
        assert page.locator('#example').is_hidden()
        assert page.locator('#gap').is_visible() and page.locator('#gap-prev').is_disabled()
        assert 'presupuesto' in page.locator('#gap-cost').inner_text()
        page.click('#gap-next')
        assert page.locator('#date').input_value()=='2026-01-15'
        page.click('#gap-prev')
        assert page.locator('#date').input_value()=='2026-01-05'
        page.locator('.explorer').screenshot(path=str(LAB/'sin-entrada.png'))
        page.click('#gap-ref')
        assert page.locator('#scenario').input_value()=='WS_Anual'
        assert '05/01/2026' in page.locator('#trade-title').inner_text()
        page.fill('#date','2026-01-04')
        page.locator('#date').dispatch_event('change')
        assert 'Sin barras' in page.locator('#missing-text').inner_text()
        page.click('#reset')
        assert page.locator('#example').is_visible()
        page.click('#fill-detail summary')
        assert page.locator('#fill-table tr').count()==5
        page.click('#fill-table button[data-run=WS_Reciente_5s]')
        assert page.locator('#scenario').input_value()=='WS_Reciente_5s'
        assert '1.324,90' in page.locator('#metrics').inner_text()
        assert page.locator('#trial-table tr').count()==6
        assert '827,55' in page.locator('#trial-table').inner_text()
        page.click('#trial-card summary')
        assert page.locator('#trial-detail tr').count()==6
        page.locator('#trial-card').screenshot(path=str(LAB/'controles.png'))
        size(page,360,760)
        size(page,1420,970)
        page.click('#delay-table button[data-run=WS_Ticks]')
        page.locator('#cost').evaluate("e=>{e.value='5';e.dispatchEvent(new Event('input'))}")
        assert '-87,45' in page.locator('#simulated').inner_text()
        page.locator('#by-slot button').first.click()
        assert page.locator('#slot').input_value()=='0'
        page.locator('#heatmap button').first.click()
        assert '02/01/2024' in page.locator('#trade-title').inner_text()
        labels=page.locator('#scenario option').evaluate_all("aa=>aa.map(x=>x.value)")
        for label in labels:
            page.select_option('#scenario',label)
            if page.locator('#version').inner_text().lower()=='v1.10':
                page.wait_for_selector('#price-plot svg:visible')
                page.locator('#date').fill(page.locator('#date').get_attribute('max'))
                page.locator('#date').dispatch_event('change')
                page.wait_for_selector('#price-plot svg:visible, #missing:visible')
            for link in page.locator('#file-list a').all():
                p=ROOT/link.get_attribute('href')
                assert p.exists(),p
            assert 'NaN' not in page.locator('body').inner_text()
        assert not errors,errors[:4]
        if not quick:
            for a0 in page.locator('a[href]:not([href^="#"])').all():
                p=ROOT/a0.get_attribute('href')
                assert p.exists(),p
        b.close()
        print('OK',len(labels),'informes, escritorio y móvil, filtros, costes, gráficos y enlaces')
if __name__=='__main__':test('--rapido' in sys.argv)
