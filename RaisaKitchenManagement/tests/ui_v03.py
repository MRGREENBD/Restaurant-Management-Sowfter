"""UI smoke only. A mock bridge cannot certify native DB, payment, crypto or hardware."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
old=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in old.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("case 'vat':", "case 'layout':{let t=db.tables.find(t=>t.id===q.id);t.x=q.x;t.y=q.y;break}case 'expense':db.expenses=[{name:q.name,amount:q.amount,method:q.method,time:Date.now()}];break;case 'stockItem':db.stock=[{id:q.id,name:q.name,unit:q.unit,quantity:0}];break;case 'stockMove':db.stock[0].quantity+=q.change;break;case 'vat':")
mock=mock.replace("let subtotal=q.items.reduce((n,i)=>n+i.qty*i.price,0),vat=Math.floor((subtotal*q.vatBps+5000)/10000)","let subtotal=q.items.reduce((n,i)=>n+i.qty*i.price,0),discount=Math.floor((subtotal*(q.discountBps||0)+5000)/10000),vat=Math.floor(((subtotal-discount)*q.vatBps+5000)/10000)").replace('subtotal,vat,total:subtotal+vat','subtotal,discount,vat,total:subtotal-discount+vat')
mock=mock.replace("case 'pay':{let o=db.orders.find(x=>x.id===q.id);o.method=q.method;o.revision++;if(q.method!=='NOT_PAID'){o.status='PAID';o.paidAt=Date.now()}break}","case 'pay':{let o=db.orders.find(x=>x.id===q.id);o.method=q.method;o.revision++;if(q.method!=='NOT_PAID'){o.paid=(o.paid||0)+(q.amount??(o.total-(o.paid||0)));if(o.paid===o.total){o.status='PAID';o.paidAt=Date.now()}}break}case 'refund':{let o=db.orders.find(x=>x.id===q.id);o.refunded=(o.refunded||0)+q.amount;o.revision++;break}")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1100,'height':850});page.set_default_timeout(5000);errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 answers=[]
 def dialog(d):
  if d.type=='prompt':d.accept(answers.pop(0))
  else:d.accept()
 page.on('dialog',dialog)
 page.set_content('<div id="app"></div><div id="toast"></div>');page.add_style_tag(content=(ROOT/'style.css').read_text());page.evaluate(mock);page.evaluate((ROOT/'app.js').read_text());page.locator('#username').fill('admin');page.locator('#password').fill('test-password');page.locator('#login button').click()
 def nav(k):page.locator(f'nav [data-id={k}]').click()
 def act(k,id=None):page.locator(f'[data-action={k}]'+(f'[data-id="{id}"]' if id is not None else '')).first.click()
 def fill(f,k,v):page.locator(f'#{f} [name={k}]').fill(str(v))
 def submit(f):page.locator(f'#{f} button:not([type])').first.click()
 def wait(js):page.wait_for_function(js);page.wait_for_timeout(200)
 act('theme');wait("document.documentElement.dataset.theme==='dark'");act('lang');wait("document.documentElement.lang==='en'");act('lang');wait("document.documentElement.dir==='rtl'");act('lang');wait("document.documentElement.dir==='ltr'")
 nav('tables');act('floorPick','T1');act('floorCell','7');wait('db.tables[0].x===200 && db.tables[0].y===333');
 nav('expenses');fill('expense','name','Transport');fill('expense','amount','25.50');submit('expense');wait('db.expenses?.[0].amount===2550')
 nav('settings');page.locator('#vatForm [name=enabled]').check();fill('vatForm','rate','5');submit('vatForm');wait('db.vatBps===500');nav('new');page.locator('[data-action=tableOpen][data-id=T1]').click();page.locator('#portion-I1').select_option('half');act('add','I1');answers.append('10');act('discount');assert '৳141.75' in page.locator('.total').inner_text();act('submit');wait('db.orders[0]?.total===14175');oid=page.evaluate('db.orders[0].id');page.locator('[data-payment]').select_option('CASH');answers.append('50');act('partial',oid);wait('db.orders[0].paid===5000');page.locator('[data-payment]').select_option('BKASH');act('pay',oid);wait('db.orders[0].status==="PAID"');answers.extend(['CASH','20','Returned item']);act('refund',oid);wait('db.orders[0].refunded===2000');assert not errs,errs;b.close()
print('PASS: mock UI dark/RTL, layout, expense, discount with VAT, split payment and refund')
