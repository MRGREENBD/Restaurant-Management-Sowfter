"""Browser tests for role CRUD and historical report controls, with mock bridge only."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
old=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in old.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("role:'ADMIN',name:'admin'", "role:'ADMIN',name:'admin',user:'admin-id'")
mock=mock.replace("case 'state':", "case 'user':db.users.push({id:'new-user',username:q.username,role:q.role,disabled:false});break;case 'userUpdate':{let u=db.users.find(x=>x.id===q.id);u.username=q.username;u.role=q.role;break}case 'userDelete':db.users.find(x=>x.id===q.id).disabled=true;break;case 'userRestore':db.users.find(x=>x.id===q.id).disabled=false;break;case 'salesReport':{let total={sales:120000,orders:2,received:110000,cash:60000,bkash:50000,refunds:10000,expenses:20000,net:80000,vat:5000,discount:2000,legacyBhd:0};r={ok:true,from:q.from,to:q.to,days:[{date:q.from,...total}],total,outstanding:30000};break}case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':390,'height':844});page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
 page.set_content('<div id="app"></div><div id="toast"></div>');page.add_style_tag(content=(ROOT/'style.css').read_text());page.evaluate(mock);page.evaluate("db.users=[{id:'admin-id',username:'admin',role:'ADMIN',disabled:false}]");page.evaluate((ROOT/'app.js').read_text());page.locator('#username').fill('admin');page.locator('#password').fill('test-password');page.locator('#login button').click()
 def act(a,id=None):page.locator(f'[data-action={a}]'+(f'[data-id="{id}"]' if id is not None else '')).first.click()
 def wait(js):page.wait_for_function(js);page.wait_for_timeout(200)
 act('nav','users');page.locator('#userName').fill('waiter1');page.locator('#userPassword').fill('test-password');page.locator('#userRole').select_option('WAITER');page.locator('#userSave').click();wait('db.users.length===2')
 act('editUser','new-user');assert not page.locator('#userPassword').evaluate('(el)=>el.required');page.locator('#userName').fill('manager1');page.locator('#userRole').select_option('MANAGER');page.locator('#userSave').click();wait('db.users[1].role==="MANAGER"');act('editUser','new-user');page.locator('#userRole').select_option('ADMIN');page.locator('#userSave').click();wait('db.users[1].role==="ADMIN"');act('deleteUser','new-user');wait('db.users[1].disabled');act('restoreUser','new-user');wait('!db.users[1].disabled');assert page.locator('[data-action=deleteUser][data-id=admin-id]').count()==0
 act('nav','reports');wait('calls.some(x=>x.action==="salesReport")');page.locator('.report-table').wait_for();assert '৳1200.00' in page.locator('.report-table').inner_text();act('reportYesterday');wait('calls.filter(x=>x.action==="salesReport").length>=2');page.locator('#reportRange [name=from]').fill('2025-01-01');page.locator('#reportRange [name=to]').fill('2025-01-31');page.locator('#reportRange button:not([type])').click();wait('calls.some(x=>x.action==="salesReport"&&x.from==="2025-01-01"&&x.to==="2025-01-31")');assert not errors,errors;b.close()
print('PASS: mock mobile user create/edit/role change/delete/restore, self-delete hidden, historical report presets/date range and display')
