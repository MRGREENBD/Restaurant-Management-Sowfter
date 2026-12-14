from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<meta name="viewport" content="width=device-width, initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy')
 pg.evaluate("lang='en';draft=fresh();draft.type='DELIVERY';draft.phone='01712345678';draft.customerReady=false;page='new';show()")
 pg.locator('[data-action=customerContinue]').click();pg.wait_for_function("!busy && !draft.customerReady && document.querySelector('#toast').textContent.includes('Enter full delivery address')")
 pg.locator('#customerAddress').fill('House 3, Dhaka');pg.locator('[data-action=customerContinue]').click();pg.wait_for_function('draft.customerReady&&!busy')
 pg.evaluate("draft.address='';draft.items=[{line:'l',item:'I1',name:'Chicken Grill',portion:'half',qty:1,price:15000,note:''}];show()")
 pg.locator('[data-action=submit]').click();pg.wait_for_function("!busy && document.querySelector('#toast').textContent.includes('Enter full delivery address')");assert pg.evaluate("!calls.some(c=>c.action==='order')")
 assert pg.evaluate("()=>{draft.type='PICKUP';return customerForm().includes('Full address (optional)')}")
 assert pg.evaluate('''async()=>{const original=Native.call,old=window.clearTimeout;let captured,cleared=[];window.clearTimeout=id=>{cleared.push(id);old(id)};Native.call=(id,raw)=>{if(JSON.parse(raw).action==='auditPing'){captured=callbacks.get(id).timer;window.receive(id,'{"ok":true}')}else original(id,raw)};try{let r=await api('auditPing');return r.ok&&captured!=null&&cleared.includes(captured)&&![...callbacks.values()].some(c=>c.timer===captured)}finally{Native.call=original;window.clearTimeout=old}}''')
 assert not errors,errors;b.close()
print('PASS: delivery required address on Continue and Submit, pickup optional address, native bridge timer cleanup (mock bridge)')
