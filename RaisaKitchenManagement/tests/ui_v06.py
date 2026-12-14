"""Browser-only regression for 3-character password and PDF buttons."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
old=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in old.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("role:'ADMIN',name:'admin'", "role:'ADMIN',name:'admin',user:'admin-id'")
mock=mock.replace("case 'state':", "case 'user':db.users.push({id:'new-user',username:q.username,role:q.role,disabled:false});break;case 'userUpdate':break;case 'receiptPdf':break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844});page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<div id="app"></div><div id="toast"></div>');page.add_style_tag(content=(ROOT/'style.css').read_text());page.evaluate(mock);page.evaluate("db.users=[];db.orders=[{id:'order-a',status:'ACTIVE',method:'NOT_PAID',kitchen:'QUEUED',currency:'BDT',total:45000,revision:1,items:[],type:'PICKUP'},{id:'order-b',status:'PAID',method:'CASH',kitchen:'READY',currency:'BDT',total:45000,revision:2,items:[],type:'PICKUP'}]");page.evaluate((ROOT/'app.js').read_text());page.locator('#username').fill('admin');page.locator('#password').fill('abc');page.locator('#login button').click()
 for id in ['order-a','order-b']:
  for a,m in [('sharePdf','share'),('savePdf','save'),('printPdf','print')]:
   page.locator(f'[data-action={a}][data-id={id}]').click();page.wait_for_function(f'calls.some(x=>x.action==="receiptPdf"&&x.mode==="{m}"&&x.id==="{id}")');page.wait_for_timeout(50)
 page.locator('nav [data-id=users]').click();page.locator('#userName').fill('waiter1');page.locator('#userPassword').fill('ab');page.locator('#userSave').click();assert not page.evaluate('calls.some(x=>x.action==="user")');page.locator('#userPassword').fill('abc');page.locator('#userSave').click();page.wait_for_function('db.users.length===1');assert page.evaluate('calls.find(x=>x.action==="user").password')=='abc';page.wait_for_timeout(200);page.locator('[data-action=editUser]').click();page.locator('#userPassword').fill('xyz');page.locator('#userSave').click();page.wait_for_function('calls.some(x=>x.action==="userUpdate"&&x.password==="xyz")');assert not errors,errors;b.close()
print('PASS: mock UI 3-character create/edit, 2-character rejected, PDF share/save/print for active and paid orders')
