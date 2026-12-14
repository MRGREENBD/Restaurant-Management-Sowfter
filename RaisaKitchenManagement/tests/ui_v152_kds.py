from pathlib import Path
import ast,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'").replace("case 'state':","case 'kitchen':db.orders.find(x=>x.id===q.id).kitchen=q.kitchen;break;case 'presentationSettings':db.presentation=q;break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('abc');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');pg.evaluate('''()=>{db.orders=['ACTIVE','ACTIVE','CLOSED_UNPAID','PAID','PAID','CANCELLED','PAID'].map((status,i)=>({id:'o'+i,queue:'010'+i,type:i===0?'DINE_IN':'PICKUP',status,kitchen:'QUEUED',fulfillment:i===4?'COLLECTED':'PENDING',kitchenClosed:i===6,created:Date.now()-60000,items:[{name:'Chicken Mandi',portion:'quarter',qty:2,note:'Less spicy'}],kotRevision:2,kitchenEventId:'ev'+i}));state.orders=db.orders;session.role='KITCHEN';page='orders';render()}''')
 assert pg.locator('[data-kds152-action=alerts]').count()==1;assert pg.locator('[data-kds-order]').count()==3;assert pg.locator('[data-action=served],[data-action=kotReprint]').count()==0
 assert pg.locator('[data-kds-order=o0] [data-action=kitchen]').count()==1
 pg.locator('[data-kds-order=o0] [data-action=kitchen]').click();pg.wait_for_function("calls.some(x=>x.action==='kitchen'&&x.kitchen==='READY'&&x.kotRevision===2)&&!busy");assert pg.locator('[data-kds-order=o0]').count()==0
 pg.locator('[data-kds152-action=ready]').click();assert 'FOOD READY' in pg.locator('[data-kds-order=o0]').inner_text()
 pg.evaluate("db.orders.find(x=>x.id==='o1').status='CLOSED_UNPAID';db.orders.find(x=>x.id==='o3').fulfillment='COLLECTED';refresh(true)");pg.wait_for_function("!document.querySelector('[data-kds-order=o1]')&&!document.querySelector('[data-kds-order=o3]')");assert pg.locator('[data-kds-order]').count()==1
 pg.locator('[data-kds152-action=full]').click();assert pg.locator('.kds152-full').count()==1;pg.locator('[data-kds152-action=full]').click()
 pg.evaluate("state.online=false;show()");assert 'Offline' in pg.locator('[data-kds152]').inner_text();pg.evaluate("state.online=true;session.role='ADMIN';page='settings';settingsOpen='appearance';render()");assert pg.locator('[name=kdsOutput]').count()==1;pg.locator('[name=kdsColumns]').select_option('3');pg.locator('#presentationForm button[type=submit]').click();pg.wait_for_function("calls.some(x=>x.action==='presentationSettings'&&x.kdsColumns===3)&&!busy")
 pg.evaluate("page='kitchenOps';state.orders=db.orders;state.presentation={kdsReady:true,kdsColumns:4};render()")
 assert pg.locator('[data-kds152-action=alerts]').count()==0;assert pg.locator('[data-kds-order]').count()>0
 for w in [320,390,768,1280]:
  pg.set_viewport_size({'width':w,'height':844});assert pg.locator('[data-kds152]').evaluate('e=>e.scrollWidth<=e.clientWidth+2'),w
 if os.getenv('RAISA_PREVIEW'):
  pg.evaluate("db.orders[1].status='ACTIVE';db.orders[3].fulfillment='PENDING';state.orders=db.orders;show()")
  pg.set_viewport_size({'width':390,'height':844});pg.screenshot(path=os.getenv('RAISA_PREVIEW')+'/RAISA_152_Kitchen_Monitor.png')
 assert not errors,errors
 print('PASS: compact monitor, ready-only action, revision, auto remove closed/collected, ready toggle, full view, offline, admin settings, 4 viewport widths (mock Native)');b.close()
