from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en'").replace("role:'ADMIN',name:'admin'","role:window.testRole,name:'test',user:'u'").replace("case 'loadDraft':", "case 'orderHistory':r={ok:true,from:q.from,to:q.to,history:db.orders,historyCount:51,historyPage:q.historyPage,historySize:50};break;case 'loadDraft':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for role in ['ADMIN','MANAGER','CASHIER','WAITER']:
  page=b.new_page();page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda x:errors.append(str(x)));page.set_content('<div id="app"></div><div id="toast"></div>');page.evaluate(mock);page.evaluate('''r=>{window.testRole=r;db.orders=[{id:'old',queue:'001',status:'PAID',type:'DINE_IN',owner:'u',currency:'BDT',total:15000,paid:15000,created:Date.now(),paidAt:Date.now(),kitchen:'SERVED',items:[]}]}''',role);page.evaluate((root/'app.js').read_text());page.locator('#username').fill('test');page.locator('#password').fill('abc');page.locator('#login button').click();page.locator('nav').wait_for()
  if role!='WAITER':
   page.locator('nav [data-id=history]').click();page.locator('#orderHistory').wait_for();assert page.locator('#orderHistory tbody tr').count()==1
   page.locator('#orderHistory [data-action=bill]').click();page.wait_for_function("calls.some(q=>q.action==='bill'&&q.id==='old')");page.wait_for_timeout(120)
   page.locator('#orderHistory [data-action=printPdf]').click();page.wait_for_function("calls.some(q=>q.action==='receiptPdf'&&q.id==='old'&&q.mode==='print')");page.wait_for_timeout(120)
   page.locator('#orderHistory [data-action=historyPage]').click();page.wait_for_function("calls.some(q=>q.action==='orderHistory'&&q.historyPage===1)");page.wait_for_timeout(120)
  else:
   assert page.locator('nav [data-id=history]').count()==0;page.locator('nav [data-id=orders]').click();assert page.locator('[data-action=bill]').count()==0;assert page.locator('[data-action=printPdf]').count()==0
   page.locator('nav [data-id=dining]').click();page.locator('[data-action=tableOpen][data-id=T1]').click();page.locator('#portion-I1').select_option('half');page.locator('[data-action=add][data-id=I1]').click();q=page.locator('[data-qty]');q.fill('১২');assert page.locator('#basketTotal').inner_text()=='৳1800.00';assert q.input_value()=='12';q.fill('0');assert q.get_attribute('aria-invalid')=='true';q.blur();assert q.input_value()=='12';q.fill('25');assert page.locator('#basketTotal').inner_text()=='৳3750.00';page.locator('[data-action=submit]').click();page.wait_for_function('window.lastOrder&&window.lastOrder.items[0].qty===25')
  assert not errors,(role,errors);page.close()
 b.close()
print('PASS: admin/manager/cashier history and receipt reprint; waiter blocked; manual Bengali quantity, invalid quantity rollback, live total and submit (mock bridge)')
