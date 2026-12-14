from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en'").replace("role:'ADMIN',name:'admin'","role:window.testRole,name:'test',user:'u'").replace("case 'loadDraft':", "case 'proShift':r={ok:true,shifts:db.shifts||[]};break;case 'shiftOpen':db.shifts=[{id:'S1',start:Date.now(),status:'OPEN',opening:q.amount,totals:{expected:q.amount}}];break;case 'shiftClose':db.shifts[0].status='CLOSED';db.shifts[0].actual=q.amount;break;case 'proAudit':r={ok:true,entries:[{seq:1,time:Date.now(),actor:'Test',action:'PAY',object:'O1'}]};break;case 'proHealth':r={ok:true,serverTime:Date.now(),protocol:17,integrity:'ok',orders:1,printJobs:1,sessions:1};break;case 'loadDraft':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for role in ['ADMIN','CASHIER','WAITER','KITCHEN']:
  page=b.new_page();page.set_default_timeout(4000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept('100'));page.set_content('<div id="app"></div><div id="toast"></div>');page.evaluate(mock);page.evaluate('r=>window.testRole=r',role);page.evaluate((root/'app.js').read_text());page.locator('#username').fill('test');page.locator('#password').fill('abc');page.locator('#login button').click();page.locator('nav').wait_for();assert page.locator('nav [data-id=new]').count()==0
  if role!='KITCHEN':
   page.locator('nav [data-id=dining]').click();assert page.locator('nav [data-id=dining]').get_attribute('aria-current')=='page';page.locator('nav [data-id=orders]').click();assert page.locator('nav [data-id=orders].active').count()==1;assert page.locator('nav .active').count()==1
  if role in ['ADMIN','CASHIER']:
   page.locator('nav [data-id=shift]').click();page.locator('[data-action=shiftOpen]').click();page.locator('[data-action=shiftClose]').click();page.wait_for_function("document.querySelector('#main').textContent.includes('CLOSED')")
  else:assert page.locator('nav [data-id=shift]').count()==0
  if role=='ADMIN':
   page.locator('nav [data-id=audit]').click();page.wait_for_function("document.querySelector('#main').textContent.includes('PAY')");page.locator('nav [data-id=health]').click();page.wait_for_function("document.querySelector('#main').textContent.includes('SQLite: ok')")
  assert not errors,(role,errors);page.close()
 b.close()
print('PASS: no New Order tab, selected navigation, shift open/close, audit, health, role visibility (mock bridge)')
