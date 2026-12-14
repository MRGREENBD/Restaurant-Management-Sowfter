"""Real Chromium, mocked bridge: restricted waiter and unrestricted other staff."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
old=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in old.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("role:'ADMIN',name:'admin'","role:window.testRole,name:'tester',user:'u'").replace("case 'pending':r={ok:true,pending:[]}","case 'pending':r={ok:true,pending:window.testPending}")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for role in ['WAITER','ADMIN','MANAGER','CASHIER']:
  page=b.new_page(viewport={'width':390,'height':844});page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content('<div id="app"></div><div id="toast"></div>');page.evaluate(mock)
  page.evaluate('''role=>{window.testRole=role;db.services={DINE_IN:true,PICKUP:true,DELIVERY:true};db.orders=['DINE_IN','PICKUP','DELIVERY'].map((type,i)=>({id:'O'+i,owner:'u',status:'ACTIVE',type,queue:'00'+i,table:i===0?'T1':'',tableName:'Table 1',name:'PRIVATE'+i,phone:'0170000000'+i,currency:'BDT',total:10000,revision:1,items:[],created:Date.now(),kitchen:'QUEUED'}));window.testPending=db.orders.map(o=>({id:o.id,state:'REJECTED',data:o,error:'test'}))}''',role)
  page.evaluate((ROOT/'app.js').read_text());page.locator('#username').fill('test');page.locator('#password').fill('abc');page.locator('#login button').click();page.locator('nav').wait_for()
  for service in ['pickup','delivery']:assert page.locator(f'nav [data-id={service}]').count()==int(role!='WAITER')
  if role=='WAITER':
   assert page.locator('main').get_by_text('Table 1',exact=False).count()>0
   page.locator('nav [data-id=orders]').click();assert page.locator('article.order').count()==1;assert 'PRIVATE1' not in page.locator('main').inner_text();assert 'PRIVATE2' not in page.locator('main').inner_text()
   assert page.locator('[data-action=closeOrder]').count()==0;assert page.locator('[data-action=pay]').count()==0
   page.locator('nav [data-id=pending]').click();assert page.locator('main .order').count()==1
   page.locator('nav [data-id=new]').click();assert page.locator('[data-id=PICKUP], [data-id=DELIVERY]').count()==0
  else:
   page.locator('nav [data-id=orders]').click();assert page.locator('article.order').count()==3
  assert not errors,errors;page.close()
 b.close()
print('PASS: waiter dining-only menus/orders/pending, no close/pay; Admin/Manager/Cashier retain all three services (mock bridge)')
