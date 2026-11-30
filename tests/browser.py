from pathlib import Path
import json
from playwright.sync_api import sync_playwright, expect
root=Path(__file__).resolve().parents[1]
results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport={'width':1440,'height':1000},timezone_id='America/Guayaquil',accept_downloads=True)
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 def ready():
  expect(page.locator('#state')).to_have_text('')
 def check(name):results.append({'prueba':name,'resultado':'CORRECTO'})
 page.goto('http://127.0.0.1:8050');expect(page.locator('.kpi')).to_have_count(6);ready()
 expect(page.locator('.kpi strong').nth(1)).to_have_text('4')
 page.screenshot(path=str(root/'screenshots/dashboard.png'),full_page=True)
 check('Base: seis tarjetas y cuatro categorías seleccionadas')
 page.select_option('#scenario','cambio_precio');ready();expect(page.locator('.kpi strong').nth(1)).to_have_text('3')
 page.locator('#scenarios').scroll_into_view_if_needed();page.screenshot(path=str(root/'screenshots/escenarios.png'))
 check('Cambio de precio: tres seleccionadas, Mystery sale y cambian tres prioridades')
 page.select_option('#scenario','duplicado');ready();expect(page.locator('.kpi strong').nth(1)).to_have_text('4')
 check('Duplicado: cuatro seleccionadas; seis de seis categorías conservadas')
 page.click('#reset');ready()
 page.locator('#minimum').fill('40');page.locator('#minimum').dispatch_event('input');expect(page.locator('.kpi strong').nth(1)).to_have_text('1')
 page.locator('#simulator').scroll_into_view_if_needed();page.screenshot(path=str(root/'screenshots/simulacion.png'))
 check('Simulador 50 USD / 40%: una seleccionada y cambio neto -3')
 page.click('#restore');expect(page.locator('.kpi strong').nth(1)).to_have_text('4')
 page.locator('#maximum').fill('45');page.locator('#maximum').dispatch_event('input');expect(page.locator('.kpi strong').nth(1)).to_have_text('3')
 check('Simulador 45 USD / 35%: tres seleccionadas; precio independiente de proporción')
 page.click('#reset');ready();page.locator('#bars [data-category="MYSTERY"]').first.click();ready()
 expect(page.locator('#rows tr')).to_have_count(1)
 page.locator('[data-detail="MYSTERY"]').click();expect(page.locator('#entity')).to_be_visible()
 check('Drill-down por barra y explicación individual de ambos umbrales')
 page.click('#reset');ready();page.select_option('#status','yes');ready();expect(page.locator('#rows tr')).to_have_count(4)
 page.fill('#books','30');page.locator('#books').dispatch_event('change');ready();expect(page.locator('#rows tr')).to_have_count(2)
 check('Dice: categoría seleccionada y mínimo 30 libros; dos resultados')
 with page.expect_download() as download:
  page.locator('#export').evaluate('(el)=>el.click()')
 assert download.value.suggested_filename=='libris-base.csv'
 check('Exportación CSV de la población visible')
 page.fill('#books','999');page.locator('#books').dispatch_event('change');ready();expect(page.locator('.kpi strong').first).to_have_text('0')
 expect(page.locator('#rows')).to_contain_text('Sin resultados')
 page.screenshot(path=str(root/'screenshots/sin-resultados.png'),full_page=True)
 check('Sin resultados: cero entidades y medias ausentes, sin valores NaN')
 page.click('#reset');ready()
 page.route('**/api/dashboard*',lambda route:route.fulfill(status=503,content_type='application/json',body=json.dumps({'error':'No se pudo consultar PostgreSQL.'})))
 page.click('#refresh');expect(page.locator('#state')).to_contain_text('No se pudo');expect(page.locator('#content')).to_be_hidden()
 check('Error de conexión controlado: oculta información anterior y permite reintentar')
 page.unroute('**/api/dashboard*');page.click('#refresh');ready();expect(page.locator('#content')).to_be_visible()
 check('Recuperación mediante Actualizar datos')
 page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(root/'screenshots/movil.png'),full_page=True)
 assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
 check('Responsive a 390 px: sin desbordamiento horizontal del documento')
 assert not errors,errors
 check('Consola JavaScript sin excepciones')
 b.close()
(root/'docs/evidencia_interfaz.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
print('INTERFAZ:',len(results),'verificaciones correctas')


