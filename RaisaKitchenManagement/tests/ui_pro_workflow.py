"""Actual browser with mock Android bridge; not a native device test."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
old=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in old.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:window.mode||'HOST',lang:'en'").replace("role:'ADMIN',name:'admin'","role:window.role,name:'Tester',user:'u'").replace("case 'loadDraft':r={ok:true,data:{}};break;", """case 'resume':r=window.resume?{ok:true,signedIn:true,role:window.role,name:'Tester',user:'u'}:{ok:true,signedIn:false};break;
case 'loadDraft':r={ok:true,data:window.savedDraft||{}};break;case 'uiLoad':r={ok:true,data:window.savedUi||{}};break;case 'uiSave':window.savedUi=q.data;break;
case 'served':db.orders[0].kitchen='SERVED';break;case 'kitchen':db.orders[0].kitchen=q.kitchen;break;
case 'displayRead':if(q.code!=='083527'){r={ok:false,error:'Display disabled or invalid code'};break;}r={ok:true,restaurant:'Raisa',orders:[{queue:'025',date:'2026-12-12',type:'DINE_IN',status:'READY'}]};break;case 'displayResume':r={ok:true,code:''};break;
case 'displaySettings':db.customerDisplay={enabled:q.enabled,code:'083527'};break;""")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 def start(role,restore=False,mode='HOST'):
  page=b.new_page(viewport={'width':900,'height':650});page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content('<div id="app"></div><div id="toast"></div>');page.evaluate(mock);page.evaluate('''([r,s,m])=>{window.role=r;window.resume=s;window.mode=m;db.orders=[{id:'O1',type:'DINE_IN',owner:'u',status:'ACTIVE',table:'T1',tableName:'Table 1',queue:'025',kitchen:r==='KITCHEN'?'QUEUED':'READY',currency:'BDT',revision:1,created:Date.now(),items:[],total:85000}];if(s){window.savedDraft={id:'D1',type:'DINE_IN',table:'T1',revision:0,currency:'BDT',items:[{line:'L1',item:'I1',name:'Chicken Grill',portion:'Half',qty:2,price:15000}]};window.savedUi={page:'new',cat:'',query:''};}}''',[role,restore,mode]);page.evaluate((ROOT/'app.js').read_text());return page,errors
 def login(page):
  page.locator('#username').fill('tester');page.locator('#password').fill('abc');page.locator('#login button').click();page.locator('nav').wait_for()
 page,errors=start('KITCHEN');login(page);page.locator('[data-action=kitchen][data-id="O1|READY"]').click();page.wait_for_function("db.orders[0].kitchen==='READY'");assert page.locator('[data-action=kitchen][data-id="O1|SERVED"]').count()==0;assert not errors,errors;page.close()
 page,errors=start('WAITER');login(page);page.locator('nav [data-id=orders]').click();assert page.locator('[data-action=served]').count()==0;assert page.locator('[data-action=closeOrder],[data-action=pay]').count()==0;assert not errors,errors;page.close()
 page,errors=start('WAITER',True);page.locator('nav [data-id=dining].active').wait_for();assert page.locator('nav [data-id=new]').count()==0;page.locator("[data-action=submit]").wait_for();assert not errors,errors;page.close()
 page,errors=start('ADMIN');login(page);page.locator('nav [data-id=settings]').click();page.locator('[data-action=displayEnable]').click();page.wait_for_function("db.customerDisplay?.enabled===true");assert not errors,errors;page.close()
 page,errors=start('ADMIN',False,'CLIENT');page.locator('[data-action=displayEnter]').click();page.locator('#displayPin').fill('12345');page.locator('#displayLogin button').click();page.locator('#loginNotice').filter(has_text='Enter exactly 6 digits').wait_for();page.locator('#displayPin').fill('999999');page.locator('#displayLogin button').click();page.locator('#loginNotice').filter(has_text='Display disabled or invalid code').wait_for();page.locator('#displayPin').fill('০৮৩৫২৭');page.locator('#displayLogin button').click();page.locator('.display-card.display-ready').wait_for();assert '#025' in page.locator('.display-card').inner_text();assert page.locator('nav').count()==0;page.locator('[data-action=displayExit]').click();page.locator('#login').wait_for();assert not errors,errors;page.close();b.close()
print('PASS: kitchen ready, waiter no served/no close, resume draft+screen, admin display config, customer display read/exit (mock bridge)')
