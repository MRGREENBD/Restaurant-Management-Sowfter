"""Mock bridge: checks request payload, buttons and role visibility, not Android print output."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en'").replace("role:'ADMIN',name:'admin'","role:window.testRole,name:'test',user:'u'").replace("case 'loadDraft':", "case 'receiptSettings':db.receiptSettings=q;break;case 'billRequest':Object.assign(db.orders.find(o=>o.id===q.id),{billRequested:true,receiptState:'PENDING',billEventId:q.op});break;case 'close':Object.assign(db.orders.find(o=>o.id===q.id),{status:'CLOSED_UNPAID'});break;case 'loadDraft':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for role in ['ADMIN','MANAGER','CASHIER','WAITER']:
  page=b.new_page();page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda x:errors.append(str(x)));page.on('dialog',lambda d:d.accept());page.set_content('<div id="app"></div><div id="toast"></div>');page.evaluate(mock);page.evaluate('''r=>{window.testRole=r;db.receiptSettings={autoBill:true,lockAfterRequest:true,defaultMode:'NO_PRINT'};db.orders=['DINE_IN','PICKUP','DELIVERY'].map((type,i)=>({id:'o'+i,queue:'00'+i,status:'ACTIVE',type,owner:'u',table:i===0?'T1':'',currency:'BDT',total:85050,paid:0,created:Date.now(),revision:1,kitchen:'SERVED',items:[],receiptState:'NOT_PRINTED'}))}''',role);page.evaluate((root/'app.js').read_text());page.locator('#username').fill('test');page.locator('#password').fill('abc');page.locator('#login button').click();page.locator('nav').wait_for();page.locator('nav [data-id=orders]').click()
  if role=='WAITER':
   assert page.locator('[data-action=pay],[data-action=payPrint],[data-action=closeOrder]').count()==0
   page.locator('[data-action=billRequest][data-id=o0]').click();page.wait_for_function("calls.some(q=>q.action==='billRequest'&&q.id==='o0'&&q.revision===1)");page.locator('[data-action=billRequest][data-id=o0]').wait_for(state='detached');assert page.locator('[data-action=edit][data-id=o0]').count()==0
  else:
   for oid,act,flag in [('o0','pay',False),('o1','payPrint',True),('o2','pay',False)]:
    page.locator(f'[data-action=paymentMethod][data-id="{oid}|CASH"]').click();page.locator(f'[data-tender={oid}]').fill('1000');page.locator(f'[data-action={act}][data-id={oid}]').click();page.wait_for_function('id=>db.orders.find(x=>x.id===id).status==="PAID"',arg=oid);page.locator(f'[data-action=pay][data-id={oid}]').wait_for(state='detached');q=page.evaluate('id=>calls.find(q=>q.action==="pay"&&q.id===id)',oid);assert q['printReceipt']==flag and q['tendered']==100000 and q['revision']==1
   if role=='ADMIN':
    page.locator('nav [data-id=settings]').click();page.locator('#receiptSettings [name=autoBill]').uncheck();page.locator('#receiptSettings [name=defaultMode]').select_option('PRINT');page.locator('#receiptSettings button').click();page.wait_for_function("calls.some(q=>q.action==='receiptSettings'&&q.autoBill===false&&q.defaultMode==='PRINT')")
  assert not errors,(role,errors);page.close()
 b.close()
print('PASS: all services pay/print vs paperless payload; role restrictions, bill revision and settings (mock bridge)')
