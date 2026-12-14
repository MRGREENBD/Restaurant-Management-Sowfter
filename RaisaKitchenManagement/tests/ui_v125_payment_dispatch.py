from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for method,action in [(m,a) for m in ['CASH','BKASH','CARD'] for a in ['pay','payPrint']]:
  pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)));pg.on('dialog',lambda d:d.accept());pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate("db.paymentSettings={CASH:true,BKASH:true,CARD:true};db.orders=[{id:'o',queue:'001',status:'ACTIVE',type:'PICKUP',owner:'u',currency:'BDT',total:85000,paid:20000,created:Date.now(),revision:1,kitchen:'READY',items:[],payments:[{method:'CASH',amount:20000,tendered:20000}]}];");pg.evaluate((root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.locator('[data-action=moreMenu]').click();pg.locator('#moreDialog [data-id=orders]').click();pg.locator(f'[data-action=paymentMethod][data-id="o|{method}"]').click()
  assert pg.locator('[data-pay-ref=o]').is_visible()==(method=='BKASH');assert pg.locator('[data-tender=o]').is_visible()==(method=='CASH')
  if method=='BKASH':pg.locator('[data-pay-ref=o]').fill('BKASH123')
  if method=='CASH':pg.locator('[data-tender=o]').fill('1000')
  assert pg.locator(f'[data-action=paymentMethod][data-id="o|{method}"] svg').count()==1
  pg.locator(f'[data-action={action}][data-id=o]').click();pg.locator('[data-custom-confirm]').click();pg.wait_for_function('calls.some(q=>q.action==="pay")');q=pg.evaluate('calls.filter(q=>q.action==="pay").at(-1)');assert q['amount']==65000 and q['method']==method,q
  assert q['printReceipt']==(action=='payPrint'),q
  if method=='CASH':assert q['tendered']==100000,q
  else:assert q.get('reference','')==('BKASH123' if method=='BKASH' else ''),q
  assert not errors,errors;pg.close()
 b.close()
print('PASS: all six method × print/no-print combinations, full outstanding amount after prior payment for Cash, bKash and Card; Cash tender; bKash reference only; SVG icons (mock bridge)')
