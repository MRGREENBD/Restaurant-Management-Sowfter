from pathlib import Path
import ast, os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("case 'state':", "case 'customerLookup':r={ok:true,suggestions:q.phone.startsWith('017')?[{phone:'01712345678',address:'House 12, Road 5, Dhaka'},{phone:'01712345678',address:'Older duplicate phone'},{phone:'01712345990',address:'Mirpur 10, Dhaka'},{phone:'01712345691',address:'Uttara'},{phone:'01712345692',address:'Another home'}]:[]};break;case 'state':")
out=Path(os.getenv('RAISA_SCREEN_DIR','/mnt/data/work173'));out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<meta name="viewport" content="width=device-width, initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');pg.evaluate("lang='en';theme='emerald';draft=fresh();draft.type='DELIVERY';page='new';show()")
 assert pg.locator('.customer-gated').count()==0;assert pg.locator('#customerPhone').count()==0;assert pg.locator('[data-action=submit]').inner_text().strip()=='Checkout'
 pg.evaluate("addQuick(state.items[0],'quarter');show()")
 pg.screenshot(path=str(out/'menu164.png'),full_page=True)
 pg.locator('[data-action=submit]').click();d=pg.locator('dialog.delivery164');d.wait_for();assert d.locator('[name=address]').is_visible();assert d.locator('[name=name]').count()==0;assert d.locator('input,textarea').count()==2
 d.locator('button[type=submit]').click();assert 'mobile number' in d.locator('[role=alert]').inner_text();assert pg.evaluate('!window.lastOrder')
 for w in [320,390,768,1280]:
  pg.set_viewport_size({'width':w,'height':844});assert d.evaluate('el=>el.scrollWidth<=el.clientWidth+1'),w;assert d.locator('.confirm-actions').evaluate('el=>Math.abs(el.children[0].getBoundingClientRect().top-el.children[1].getBoundingClientRect().top)<2'),w
 pg.set_viewport_size({'width':390,'height':844});d.locator('[name=phone]').fill('');d.locator('[name=phone]').press('Space');d.locator('[name=phone]').fill('');pg.screenshot(path=str(out/'popup164.png'))
 d.locator('[name=phone]').fill('017123');d.locator('.saved-address-choice').first.wait_for();assert 'Best match' in d.locator('.saved-address-choice').first.inner_text();assert d.locator('.saved-address-choice').count()==3;assert 'Older duplicate phone' not in d.inner_text();pg.screenshot(path=str(out/'suggest164.png'));d.locator('.saved-address-choice').first.click();assert d.locator('[name=address]').input_value()=='House 12, Road 5, Dhaka'
 d.locator('[data-delivery164-cancel]').click();pg.wait_for_function('!busy');assert pg.evaluate('draft.items.length===1&&!window.lastOrder');pg.locator('[data-action=submit]').click();d.wait_for();d.locator('[name=phone]').fill('01955512345');d.locator('[name=address]').fill('');d.locator('button[type=submit]').click();pg.wait_for_function('window.lastOrder&&lastOrder.type==="DELIVERY"&&!busy');assert pg.evaluate('lastOrder.phone==="01955512345"&&lastOrder.address===""&&lastOrder.name===""');assert not errors,errors
 pg.evaluate("draft=fresh();draft.type='PICKUP';page='new';addQuick(state.items[0],'quarter');show()")
 pg.locator('[data-action=submit]').click();pg.locator('dialog.pickup145').wait_for();assert pg.locator('dialog.pickup145 [name=name]').count()==1;pg.locator('dialog.pickup145 [name=phone]').fill('017123');pg.locator('dialog.pickup145 .saved-address-choice').first.wait_for();assert pg.locator('dialog.pickup145 .saved-address-choice').count()==3;pg.locator('[data-pickup-back]').click();pg.wait_for_function('!busy');b.close()
print('PASS: 3 unique phone suggestions; Pickup and Delivery; Delivery menu first, 2 fields, required phone, optional visible address, best match and autofill, cancel preserves draft, empty address confirmation, four widths, unchanged pickup popup (Chromium/mock bridge)')
