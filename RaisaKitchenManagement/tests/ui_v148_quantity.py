"""Option A product quantity circles, using Chromium with mock Native bridge."""
import ast, re, os
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
def contrast(a,b):
 def lum(s):
  v=[int(x)/255 for x in re.findall(r'\d+',s)[:3]];v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v];return sum(x*y for x,y in zip(v,[.2126,.7152,.0722]))
 x,y=sorted([lum(a),lum(b)]);return (y+.05)/(x+.05)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(6000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate("db.items.push({id:'I2',name:'Alfaham Mandi',category:'C1',currency:'BDT',available:true,quarter:15000,half:30000,full:60000});db.items.push({id:'I3',name:'Water',category:'C1',currency:'BDT',available:true,variants:[{name:'500ml',price:2000,enabled:true}]});");pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.locator('[data-action=moreMenu]').click();pg.locator('#smartHeaderPanel [data-id=dining], #moreDialog [data-id=dining]').first.click();pg.locator('[data-action=tableOpen][data-id=T1]').click()
 def open_product(id='I2'):pg.locator(f'[data-action=add][data-id={id}]').click();pg.locator('#quickProductDialog').wait_for()
 def close():pg.locator('#quickProductDialog .quick-body [data-action=quickClose]').click();pg.locator('#quickProductDialog').wait_for(state='detached')
 def counts():return pg.locator('#quickProductDialog .variant-quantity').all_text_contents()
 def tap(v):pg.locator(f'#quickProductDialog [data-id={v}]').click()
 open_product();assert counts()==['0','0','0'];tap('full');tap('full');tap('full');assert counts()==['0','0','3'];assert pg.locator('#quickProductDialog [data-id=full]').get_attribute('aria-label').endswith('In basket: 3');assert pg.locator('#quickProductDialog [data-id=full]').get_attribute('aria-pressed')=='true';assert pg.locator('#quickProductDialog .variant-helper').all_text_contents()==[' In basket']*3
 if os.getenv('RAISA_PREVIEW'):pg.locator('#quickProductDialog').screenshot(path=os.environ['RAISA_PREVIEW'])
 close();open_product();assert counts()==['0','0','3'];tap('quarter');tap('half');assert counts()==['1','1','3'];close()
 # Real basket quantity edit, then reopen and verify badge recomputed from draft.
 pg.locator('[data-qty]').first.fill('7');pg.locator('[data-qty]').first.press('Tab');open_product();assert counts()==['1','1','7'];close()
 # Product counters isolated; single-size product still directly adds.
 open_product('I1');assert counts()==['0','0','0'];close();pg.locator('[data-action=add][data-id=I3]').click();assert pg.locator('#quickProductDialog').count()==0
 open_product();assert counts()==['1','1','7']
 # Whole variant card long press, direct keyboard, no accidental +1, other sizes unaffected.
 tile=pg.locator('#quickProductDialog [data-id=half]');tile.locator('strong').hover();pg.mouse.down();pg.wait_for_timeout(650);pg.mouse.up();d=pg.locator('dialog.quantity-editor');assert d.is_visible();d.locator('[data-q-number]').fill('15');d.locator('[data-q-save]').click();assert counts()==['1','15','7'],counts()
 tile=pg.locator('#quickProductDialog [data-id=quarter]');tile.click(button='right');d=pg.locator('dialog.quantity-editor');assert d.is_visible();d.locator('[data-q-number]').fill('0');d.locator('[data-q-save]').click();assert counts()==['0','15','7'],counts()
 tile=pg.locator('#quickProductDialog [data-id=full]');tile.focus();tile.press('F2');d=pg.locator('dialog.quantity-editor');d.locator('[data-q-number]').fill('99');d.locator('[data-q-number]').press('Enter');assert counts()==['0','15','99'],counts()
 close();pg.locator('[data-action=moreMenu]').hover();pg.wait_for_timeout(500);assert pg.locator('#unifiedHint').count()==1;assert pg.locator('#unifiedHint').inner_text().strip();assert not errors,errors
 print('PASS: whole size card hold, direct numeric input, right click, zero removes, F2/Enter, independent quantities and mouse tooltip (mock Native bridge)',flush=True)
 b.close()
