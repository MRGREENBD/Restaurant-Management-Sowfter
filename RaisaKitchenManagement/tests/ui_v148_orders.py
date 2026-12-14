"""Actual UI JS/CSS, mock native boundary; not Android integration."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
mock=mock.replace("case 'state':", "case 'customerBook':r={ok:true,rows:[{phone:'01712345678',name:'Rahim',address:'House 12',key:'ADDRESS\\nHouse 12',label:'Home',revision:1},{phone:'01812345678',name:'',address:'',key:'NAME\\n',revision:1}],next:''};break;case 'customerSave':case 'customerExport146':r={ok:true};break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(4000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('abc');pg.locator('#login button').click();pg.wait_for_function('session && !busy')
 pg.evaluate("state.presentation={...state.presentation,headerStyle:'MINIMAL'};render()")
 pg.locator('[data-action=moreMenu]').click();pg.locator('#smartHeaderPanel [data-id=customers]').click();pg.wait_for_function("page==='customers' && book146.rows.length===2 && !busy")
 assert pg.locator('.book147-card').count()==2;assert pg.locator('.book147-card[open]').count()==0
 pg.locator('[data-book146=add]').click();d=pg.locator('#bookEdit146');assert d.locator('input,textarea,select').count()==3;d.locator('[name=phone]').fill('01900000001');d.locator('button[type=submit]').click();pg.wait_for_function("calls.some(x=>x.action==='customerSave'&&x.phone==='01900000001'&&x.address===''&&x.name==='') && !document.querySelector('#bookEdit146')")
 pg.locator('.book147-card summary').first.click();assert pg.locator('.book147-card[open]').count()==1;pg.locator('[data-book146=edit]').first.click();d=pg.locator('#bookEdit146');assert d.locator('[name=address]').input_value()=='House 12';d.locator('[data-book-close146]').click()
 pg.locator('.book147-files summary').click();assert pg.locator('[data-book146=csv]').is_visible()
 pg.evaluate("""let sample=(id,type,kitchen,paid=0)=>({id,queue:id.slice(1),type,created:Date.now()-60000,updated:Date.now(),status:paid?'PAID':'ACTIVE',kitchen,paid:paid?85000:0,total:85000,subtotal:85000,vat:0,name:'Customer '+id,tableName:type==='DINE_IN'?'Table 1':'',items:[{name:'Chicken Mandi',qty:1,price:85000,portion:'full'}],currency:'BDT',revision:1,fulfillment:'PENDING',waiter:'Rakib'});db.orders=[sample('O101','PICKUP','READY'),sample('O102','PICKUP','PREPARING'),sample('O103','DINE_IN','QUEUED'),sample('O104','PICKUP','READY',1)];state.orders=db.orders;page='pickup';show()""")
 assert pg.locator('[data-order-toggle147]').count()==3
 assert pg.locator('.order147-body:not([hidden])').count()==0
 pg.locator('[data-order-toggle147]').first.click();assert pg.locator('.order147-body:not([hidden])').count()==1;assert pg.locator('.order147-body:not([hidden]) [data-action=bill]').count()==1
 pg.locator('[data-order-toggle147]').nth(1).click();assert pg.locator('.order147-body:not([hidden])').count()==1
 pg.evaluate('show()');assert pg.locator('.order147-body:not([hidden])').count()==1
 pg.evaluate("state.presentation.orderExpandMode='MULTIPLE';show()")
 pg.locator('[data-order-toggle147]').first.click();assert pg.locator('.order147-body:not([hidden])').count()==2
 pg.locator('[data-order-query147]').fill('Customer O102');assert pg.locator('[data-order-toggle147]').count()==1;pg.locator('[data-order-query147]').fill('')
 pg.locator('[data-order-filter147]').select_option('READY');assert pg.locator('[data-order-toggle147]').count()==2;pg.locator('[data-order-filter147]').select_option('ALL')
 pg.evaluate("page='active';show()");assert pg.locator('[data-order-toggle147]').count()==4;assert not pg.locator('#liveOrdersSection .report-scroll').is_visible()
 pg.locator('[data-order-toggle147]').first.click();assert pg.locator('.order147-body:not([hidden])').count()==1
 n=0
 for th in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
  for w in [320,390,768,1440]:
   pg.set_viewport_size({'width':w,'height':844});pg.evaluate("v=>{theme=v;document.documentElement.dataset.theme=v;show()}",th)
   assert pg.locator('#main').evaluate('e=>e.scrollWidth<=e.clientWidth+2'),(th,w);n+=1
 for st in ['CLASSIC','COMPACT','ULTRA','EXECUTIVE','STRIP','LEDGER','TILES']:
  pg.evaluate('v=>{state.presentation.orderListStyle=v;show()}',st);assert pg.locator('.order147-'+st.lower()).count()==4
 pg.evaluate("state.presentation.orderColors=false;state.presentation.orderElapsed=false;show()");assert pg.locator('.order147-neutral').count()==4;assert pg.locator('.order147-ident strong small').count()==0
 pg.evaluate("state.orders[0].phone='01712345678';state.orders[1].phone='';state.presentation.orderListStyle='ULTRA';show()")
 assert pg.locator('[data-action=whatsappReceipt]').count()==1
 pg.evaluate("state.orders[0].phone='invalid';show()")
 assert pg.locator('[data-action=whatsappReceipt]').count()==0
 pg.evaluate("state.orders[0].phone='01712345678';show()")
 pg.evaluate("session.role='CASHIER';session.permissions={...session.permissions,PDF_SHARE:false};show()")
 assert pg.locator('[data-action=whatsappReceipt]').count()==0
 pg.evaluate("session.role='ADMIN';show()")
 assert pg.locator('[data-action=whatsappReceipt]').count()==1
 assert not errors,errors
 print(f'PASS: phone-only customer form, compact customer list, original actions, expand persistence, single/multi, filters, 7 styles, status settings, {n} viewport/theme checks (mock native bridge)',flush=True)
 b.close()
