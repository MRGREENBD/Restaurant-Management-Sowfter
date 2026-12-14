"""Chromium mock bridge: UI/request payloads, not Android or bank processing."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
mock=mock.replace("o.method=q.method;o.revision++;if(q.method!=='NOT_PAID'){o.status='PAID';o.paidAt=Date.now()}","o.method=q.method;o.revision++;o.paid=(o.paid||0)+(q.amount??o.total);o.payments=[...(o.payments||[]),{method:q.method,amount:q.amount,tendered:q.tendered??q.amount,reference:q.reference}];if(o.paid===o.total){o.status='PAID';o.paidAt=Date.now()}")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(8000);err=[];pg.on('pageerror',lambda x:err.append(str(x)));pg.on('dialog',lambda d:d.accept());pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate("db.orders=[{id:'o',queue:'001',status:'ACTIVE',type:'PICKUP',owner:'u',currency:'BDT',total:85000,paid:0,created:Date.now(),revision:1,kitchen:'READY',items:[]}];");pg.evaluate((root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for()
 def nav(k):pg.locator(f'nav [data-id={k}]').click()
 assert pg.locator('.header [data-font-picker]').count()==0
 pg.locator('.header [data-action=themeOpen]').click();pg.locator('dialog [data-action=theme][data-id=midnight]').click();pg.wait_for_function("document.documentElement.dataset.theme==='midnight'");pg.locator('[data-action=themeClose]').click();nav('settings');pg.locator('.font-panel summary').click();pg.locator('[data-font-picker]').select_option('160');pg.wait_for_function("document.documentElement.dataset.font==='160'");nav('orders');assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 for method,amount,minor in [('BKASH','300',30000),('CARD','200',20000),('CASH','400',35000)]:
  pg.locator(f'[data-action=paymentMethod][data-id="o|{method}"]').click();pg.locator('[data-tender=o]').fill(amount)
  if method!='CASH':pg.locator('[data-pay-ref=o]').fill('TX123')
  pg.locator('[data-action=pay][data-id=o]').click();pg.wait_for_function('(n)=>db.orders[0].payments?.some(x=>x.amount===n)',arg=minor);pg.wait_for_timeout(350);q=pg.evaluate("calls.filter(x=>x.action==='pay').at(-1)");assert q['method']==method and q['amount']==minor,q
  if method=='CASH':assert q['tendered']==40000
  else:assert q['reference']=='TX123'
 assert pg.evaluate("db.orders[0].status==='PAID' && db.orders[0].paid===85000")
 nav('settings');pg.locator('.font-panel summary').click();pg.locator('[data-font-picker]').select_option('100');pg.wait_for_function("document.documentElement.dataset.font==='100'");nav('dining');pg.locator('[data-action=tableOpen][data-id=T1]').click();pg.locator('[data-action=variantPick][data-id="I1|1"]').click();pg.locator('[data-action=qtyPick][data-id="I1|5"]').click();pg.locator('[data-action=add][data-id=I1]').click();assert pg.locator('[data-qty]').input_value()=='5';assert 'Half' in pg.locator('.columns>section.panel').inner_text() or 'half' in pg.locator('.columns>section.panel').inner_text().lower();assert not err,err;b.close()
print('PASS: icon-only theme, settings-only font, 160% responsive, bKash/card/cash actual amounts and sequential mixed settlement, references, product variant/quantity grid (mock bridge)')
