"""UI mock bridge: history is not deleted when the queue expires; waiter sees only unpaid."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en'").replace("role:'ADMIN',name:'admin'","role:window.testRole,name:'test',user:'u'").replace("case 'loadDraft':", """case 'printHistory':r={ok:true,history:db.jobs,historyCount:db.jobs.length,historyPage:0,counts:{total:2,EXPIRED:1,PENDING:1},paperless:1};break;case 'loadDraft':""")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for role in ['ADMIN','MANAGER','CASHIER','WAITER','KITCHEN']:
  page=b.new_page();page.set_default_timeout(8000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content('<div id="app"></div><div id="toast"></div>');page.evaluate(mock);page.evaluate('''r=>{window.testRole=r;db.jobs=[{id:'old',queue:'031',role:'RECEIPT',state:'EXPIRED',created:Date.now()-3600000,error:'offline'},{id:'new',queue:'032',role:'RECEIPT',state:'PENDING',created:Date.now()}];db.orders=['ACTIVE','PAID','CLOSED_UNPAID'].map((status,i)=>({id:'o'+i,queue:'00'+i,type:'DINE_IN',status,owner:'u',currency:'BDT',total:1000,paid:status==='PAID'?1000:status==='CLOSED_UNPAID'?500:0,created:Date.now(),revision:1,kitchen:'READY',items:[]}))}''',role);page.evaluate((root/'app.js').read_text());page.locator('#username').fill('test');page.locator('#password').fill('abc');page.locator('#login button').click();page.locator('nav').wait_for()
  if role in ['WAITER','KITCHEN']:
   assert page.locator('nav [data-id=printHistory]').count()==0
   page.locator('nav [data-id=orders]').click();assert page.locator('article[data-order-status=PAID]').count()==0;assert page.locator('article.order').count()==2
   page.evaluate("db.orders[0].status='PAID';db.orders[0].paid=1000");page.locator('[data-action=refresh]').click();page.wait_for_function("document.querySelectorAll('article.order').length===1")
  else:
   page.locator('nav [data-id=printHistory]').click();page.locator('#printHistoryRange').wait_for();page.wait_for_function("document.querySelector('#main').textContent.includes('EXPIRED')");assert 'EXPIRED' not in page.locator('#printQueueJobs').inner_text();assert 'PENDING' in page.locator('#printQueueJobs').inner_text();assert page.locator('[data-action=printCancel][data-id=new]').count()==(0 if role=='CASHIER' else 2)
   page.locator('[data-action=printHistoryPdf][data-id=save]').click();page.wait_for_function("calls.some(x=>x.action==='printHistoryPdf'&&x.mode==='save')")
  assert not errors,(role,errors);page.close()
 b.close()
print('PASS: print history/queue separation, report PDF payload, role navigation and waiter paid visibility (mock bridge)')
