"""Browser mock checks live queue update without resetting settings edits."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_default_timeout(10000);page.set_content('<div id="app"></div><div id="toast"></div>');page.evaluate(mock.replace("mode:'HOST'","mode:'HOST',lang:'en'"));page.evaluate("db.jobs=[{id:'old',role:'KITCHEN',state:'FAILED',error:'offline'},{id:'new',role:'RECEIPT',state:'PENDING',error:''}]");page.evaluate((root/'app.js').read_text());page.locator('#username').fill('admin');page.locator('#password').fill('test');page.locator('#login button').click();page.locator('nav [data-id=settings]').click();queue=page.locator('#printQueueJobs');assert 'FAILED' in queue.inner_text();rate=page.locator('#vatForm [name=rate]');rate.fill('7.5');page.evaluate("db.jobs[0].state='EXPIRED';db.jobs[0].error='expired'");page.wait_for_function("!document.querySelector('#printQueueJobs').textContent.includes('KITCHEN')",timeout=12000);assert 'PENDING' in queue.inner_text();assert rate.input_value()=='7.5';assert queue.locator('[data-id=old]').count()==0;assert not errors,errors;b.close()
print('PASS: settings queue refresh hides expired job and preserves unsaved settings input (mock bridge)')
