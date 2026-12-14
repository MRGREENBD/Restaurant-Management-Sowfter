"""Mock bridge UI test for cash tender/change and pending queue display."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
old=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in old.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("case 'pending':r={ok:true,pending:[]}","case 'pending':r={ok:true,pending:window.queue||[]}")
mock=mock.replace("o.status='PAID';o.paidAt=Date.now()", "o.status='PAID';o.paidAt=Date.now();o.paid=o.total;o.payments=[{method:q.method,amount:o.total,tendered:q.tendered??o.total,change:(q.tendered??o.total)-o.total}]")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844});page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
 page.set_content('<div id="app"></div><div id="toast"></div>');page.add_style_tag(content=(ROOT/'style.css').read_text());page.evaluate(mock);page.evaluate("db.orders=[{id:'test-order',status:'ACTIVE',method:'NOT_PAID',kitchen:'QUEUED',currency:'BDT',total:45000,revision:1,items:[],type:'PICKUP'}]");page.evaluate((ROOT/'app.js').read_text());page.locator('#username').fill('admin');page.locator('#password').fill('test-password');page.locator('#login button').click()
 page.locator('[data-payment]').select_option('CASH');assert page.locator('[data-tender]').is_visible();page.locator('[data-tender]').fill('500');assert '৳50.00' in page.locator('[data-change]').inner_text();page.locator('[data-tender]').fill('400');page.locator('[data-action=pay]').click();page.wait_for_timeout(150);assert not page.evaluate('calls.some(x=>x.action==="pay")');page.locator('[data-tender]').fill('500');page.locator('[data-action=pay]').click();page.wait_for_function('db.orders[0].status==="PAID"');page.locator('[data-action=bill]').wait_for();page.wait_for_timeout(200);assert page.evaluate('calls.find(x=>x.action==="pay").tendered')==50000;summary=page.locator('.payment-summary').inner_text();assert '৳500.00' in summary and '৳50.00' in summary and '৳450.00' in summary and '৳0.00' in summary,summary
 assert page.locator('nav [data-id=stock]').count()==0
 page.evaluate("window.queue=[{id:'a',state:'REJECTED',error:'Table occupied',data:{id:'order-a',type:'DINE_IN',items:[]}},{id:'b',state:'PENDING',error:'Connection unavailable',data:{id:'order-b',type:'PICKUP',items:[]}}]");page.locator('nav [data-id=pending]').click();page.get_by_text('Connection unavailable').wait_for();assert page.get_by_text('Table occupied').count()==1;page.evaluate('window.queue=window.queue.slice(0,1)');page.locator('[data-action=refresh]').click();page.get_by_text('Connection unavailable').wait_for(state='detached');assert not errors,errors;b.close()
print('PASS: mock UI cash tender, change, insufficient cash validation, saved payment totals, inventory removed, pending/rejected refresh')
