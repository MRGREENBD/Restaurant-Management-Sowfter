"""Browser test for bill request/ack UI. Native notifications and actual transport are not mocked as passing."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
old=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in old.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("role:'ADMIN',name:'admin'", "role:window.testRole,name:'tester',user:'u'")
mock=mock.replace("case 'pending':r={ok:true,pending:[]};break;", """case 'pending':r={ok:true,pending:window.testPending||[]};break;
case 'billRequest':if(window.offline){window.testPending=[{id:q.op,state:'PENDING',error:'Offline',data:{...q,type:'DINE_IN'}}];r={ok:true,queued:true};}else{Object.assign(db.orders[0],{billRequested:true,billEventId:q.op,billRequestedAt:Date.now()});}break;
case 'billAcknowledge':Object.assign(db.orders[0],{billAcknowledgedAt:Date.now()});break;
case 'notificationSettings':db.notifications=q;break;
case 'notificationOpen':r={ok:true,id:window.openOrder||''};window.openOrder='';break;""")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 def start(role):
  page=b.new_page(viewport={'width':390,'height':844});page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content('<div id="app"></div><div id="toast"></div>');page.evaluate(mock);page.evaluate('''role=>{window.testRole=role;db.services={DINE_IN:true,PICKUP:true,DELIVERY:true};db.orders=[{id:'O1',type:'DINE_IN',status:'ACTIVE',owner:'u',table:'T1',tableName:'Table 1',total:85000,revision:1,currency:'BDT',items:[],created:Date.now(),queue:'025',billRequested:role!=='WAITER',billEventId:'event1'}]}''',role);page.evaluate((ROOT/'app.js').read_text());page.locator('#username').fill('tester');page.locator('#password').fill('abc');page.locator('#login button').click();page.locator('nav').wait_for();return page,errors
 page,errors=start('WAITER');page.locator('nav [data-id=orders]').click();assert page.locator('[data-action=billAcknowledge],[data-action=closeOrder],[data-action=pay]').count()==0
 page.evaluate('window.offline=true');page.locator('[data-action=billRequest]').click();page.wait_for_function('window.testPending?.length===1');page.wait_for_timeout(150);page.locator('nav [data-id=pending]').click();assert page.locator('main .order').count()==1;assert page.locator('[data-action=fixPending]').count()==0;assert not errors,errors;page.close()
 for role in ['ADMIN','MANAGER','CASHIER']:
  page,errors=start(role);assert page.locator('#billRequestCount').inner_text().endswith('1');page.locator('#billRequestCount').click();page.locator('.bill-inbox').wait_for();page.locator('.bill-inbox [data-action=billAcknowledge]').click();page.wait_for_function('db.orders[0].billAcknowledgedAt>0');page.wait_for_timeout(150);assert page.locator('#billRequestCount').inner_text().endswith('0');assert page.evaluate("calls.find(c=>c.action==='billAcknowledge').event")=='event1';assert page.evaluate("db.orders[0].status")=='ACTIVE';page.locator('[data-action=openBillOrder]').click();page.locator('article.order').wait_for();assert page.locator('[data-action=closeOrder]').count()==1
  if role=='ADMIN':
   page.locator('nav [data-id=settings]').click();page.locator('#notificationSettings [name=sound]').uncheck();page.locator('#notificationSettings [name=repeat]').select_option('60');page.locator('#notificationSettings button:not([type])').click();page.wait_for_function('db.notifications?.repeat===60');assert page.evaluate('db.notifications.sound')==False
  assert not errors,errors;page.close()
 b.close()
print('PASS: waiter queued bill request, safe pending display, cashier/manager/admin acknowledgement without closure, notification preferences (mock bridge)')
