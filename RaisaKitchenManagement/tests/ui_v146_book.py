"""Actual checkout and studio UI, mock native bridge (not Android)."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
mock=mock.replace("case 'state':", "case 'customerLookup':r={ok:true,suggestions:[{phone:'01712345678',name:'Rahim',address:'House 12'}]};break;case 'printStudio':db.printStudio=q.data;break;case 'state':")
mock=mock.replace("case 'state':", "case 'customerBook':r={ok:true,rows:[{phone:'01712345678',name:'Rahim',address:'House 12',key:'ADDRESS\\nHouse 12',label:'Home',revision:1}],next:''};break;case 'customerSave':case 'customerDelete':case 'customerImport':case 'customerExport146':case 'customerContact146':r={ok:true,saved:1,skipped:0};break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(4000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('abc');pg.locator('#login button').click();pg.wait_for_function('session && !busy')

 pg.evaluate("state.presentation={...state.presentation,headerStyle:'MINIMAL'};render()")
 pg.locator('[data-action=moreMenu]').click();pg.locator('#smartHeaderPanel [data-id=customers]').click();pg.wait_for_function("page==='customers' && book146.rows.length===1 && !busy")
 pg.locator('.book147-card summary').first.click();pg.locator('[data-book146=edit]').click();d=pg.locator('#bookEdit146');d.locator('[name=address]').fill('New house');d.locator('button[type=submit]').click();pg.wait_for_function("calls.some(x=>x.action==='customerSave'&&x.address==='New house') && !document.querySelector('#bookEdit146')")
 pg.locator('[data-book146=delete]').click();pg.locator('[data-book-delete-confirm146]').click();pg.wait_for_function("calls.some(x=>x.action==='customerDelete') && !document.querySelector('#bookDelete146')")
 pg.evaluate("window.import146('customers',JSON.stringify([{phone:'01712345678',name:'Rahim',address:'Office'}]))");pg.locator('[data-import-confirm146]').click();pg.wait_for_function("calls.some(x=>x.action==='customerImport') && !document.querySelector('#bookImport146')")
 pg.evaluate("document.querySelector('.book147-card').open=true");pg.locator('[data-book-select146]').check();pg.locator('.book147-files summary').click();pg.locator('[data-book146=xlsx]').click();pg.wait_for_function("calls.some(x=>x.action==='customerExport146' && x.format==='xlsx' && x.phones[0]==='01712345678')")
 assert pg.evaluate("parseCsv146('phone,name,address\\n01712345678,Sample,\"House, Road\"')[0].address==='House, Road'")
 assert pg.evaluate("permissionEditor({role:'CASHIER',id:'c',username:'cash'}).includes('CUSTOMER_EXPORT')")
 n=0
 for th in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
  for w in [320,390,768,1440]:
   pg.set_viewport_size({'width':w,'height':844});pg.evaluate("v=>{theme=v;document.documentElement.dataset.theme=v;show()}",th)
   assert pg.locator('#main').evaluate('e=>e.scrollWidth<=e.clientWidth+2'),(th,w);n+=1
   pg.locator('[data-action=moreMenu]').click();assert pg.locator('#smartHeaderPanel').evaluate('e=>e.scrollWidth<=e.clientWidth+2'),(th,w);pg.locator('[data-action=moreMenu]').click();n+=1
 print(f'PASS: customer navigation, edit/delete/import/export payloads, CSV parser, permissions and {n} theme/viewport overflow checks (mock bridge)',flush=True)
 assert not errors,errors;b.close()
