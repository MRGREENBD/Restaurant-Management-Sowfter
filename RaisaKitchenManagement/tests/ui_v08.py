"""Browser UI tests with mock native bridge; server policy verified separately by source inspection."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
old=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in old.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("role:'ADMIN',name:'admin'","role:window.testRole,name:'tester',user:'u'")
mock=mock.replace("case 'state':", "case 'services':db.services={DINE_IN:q.DINE_IN,PICKUP:q.PICKUP,DELIVERY:q.DELIVERY};break;case 'expense':db.expenses=[{...q,id:q.id||'E1',time:Date.now()}];break;case 'salesReport':r={ok:true,from:q.from,to:q.to,total:{sales:0,orders:0,received:0,cash:0,bkash:0,refunds:0,expenses:0,expenseRecorded:0,net:0,vat:0,discount:0},days:[],employees:[],types:[],outstanding:0};break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for role in ['ADMIN','CASHIER','WAITER','KITCHEN']:
  page=b.new_page(viewport={'width':390,'height':844});page.set_default_timeout(5000);errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.set_content('<div id="app"></div><div id="toast"></div>');page.add_style_tag(content=(ROOT/'style.css').read_text());page.evaluate(mock);page.evaluate('(r)=>{window.testRole=r;db.orders=[{id:"O1",owner:"u",status:"ACTIVE",type:"DINE_IN",table:"T1",tableName:"Table 1",currency:"BDT",total:10000,revision:1,items:[],created:Date.now(),kitchen:"QUEUED"}]}',role);page.evaluate((ROOT/'app.js').read_text());page.locator('#username').fill('test');page.locator('#password').fill('abc');page.locator('#login button').click();page.locator('nav').wait_for();
  if role=='WAITER':page.locator('nav [data-id=orders]').click()
  page.locator('article.order').wait_for();assert page.locator('[data-action=closeOrder]').count()==int(role in ['ADMIN','CASHIER']);assert page.locator('[data-action=pay]').count()==int(role in ['ADMIN','CASHIER']);assert page.locator('[data-action=cancel]').count()==int(role=='ADMIN')
  if role=='ADMIN':
   page.locator('nav [data-id=settings]').click();page.locator('#servicesForm [name=DELIVERY]').uncheck();page.locator('#servicesForm button').click();page.wait_for_function('db.services?.DELIVERY===false');page.locator('nav [data-id=delivery]').wait_for(state='detached');page.locator('nav [data-id=pickup]').click();page.locator('[data-action=newService][data-id=PICKUP]').click();page.locator('[data-draft=name]').wait_for();page.locator('nav [data-id=reports]').click();page.locator('[data-action=reportPdf][data-id=save]').click();page.wait_for_function('calls.some(q=>q.action==="reportPdf" && q.mode==="save")');page.locator('nav [data-id=expenses]').click();page.locator('#expense [name=name]').fill('Rent');page.locator('#expense [name=amount]').fill('500');page.locator('#expense [name=category]').fill('Rent');page.locator('#expense [name=paymentStatus]').select_option('UNPAID');page.locator('#expense button:not([type])').click();page.wait_for_function('db.expenses?.[0]?.paymentStatus==="UNPAID"');page.locator('[data-action=editExpense]').click();assert page.locator('#expense [name=amount]').input_value()=='500.00';page.locator('[data-action=lang]').click();page.wait_for_function("document.documentElement.lang==='en'");page.locator('[data-action=lang]').click();page.wait_for_function("document.documentElement.lang==='bn'")
  assert not errs,errs;page.close()
 b.close()
print('PASS: mocked cashier/waiter/kitchen controls, service settings, pickup, overview PDF action, expense edit, language switch')
