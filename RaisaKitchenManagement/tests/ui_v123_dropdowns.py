"""Regression: preserve native selects, remove duplicate grid triggers globally.
Chromium mock bridge; not Android runtime or production DB."""
import ast
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(6000)
 errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock)
 pg.evaluate("db.paymentSettings={CASH:true,BKASH:true,CARD:true};db.orders=[{id:'o',queue:'001',status:'ACTIVE',type:'PICKUP',owner:'u',currency:'BDT',total:28000,paid:0,created:Date.now(),revision:1,kitchen:'READY',items:[]}]")
 pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for()
 targets={'expenses':['#expense select[name=method]','#expense select[name=paymentStatus]'],'users':['#userRole'],'settings':['form.printer select[name=transport]','form.printer select[name=width]','#navigationForm select[name=style]','#navigationForm select[name=position]','#navigationForm select[name=size]'],'history':['#historyRange select[name=type]','#historyRange select[name=status]']}
 def no_duplicates():
  assert pg.locator('.quick-choice-trigger,#choiceDialog,[data-choice-enhanced]').count()==0
  assert 'Select from grid' not in pg.locator('#app').inner_text()
  assert 'গ্রিড থেকে নির্বাচন' not in pg.locator('#app').inner_text()
 def go(name):
  pg.evaluate('(name)=>{page=name;render();document.querySelectorAll("#main details").forEach(x=>x.open=true)}',name)
 checks=0
 for language in ['en','bn']:
  pg.evaluate('(v)=>lang=v',language)
  for name,selectors in targets.items():
   go(name);no_duplicates()
   for selector in selectors:
    ls=pg.locator(selector);assert ls.count()>0,(name,selector)
    for loc in ls.all():
     detail=loc.locator('xpath=ancestor::details[1]')
     if detail.count() and not detail.evaluate('x=>x.open'): detail.locator('summary').first.click()
     assert loc.is_visible() and loc.is_enabled(),selector
     vals=loc.locator('option:not(:disabled)').evaluate_all('xs=>xs.map(x=>x.value)');assert len(vals)>1,selector
     loc.select_option(vals[-1]);assert loc.input_value()==vals[-1],selector
     no_duplicates();checks+=1
   pg.evaluate('show();document.querySelectorAll("#main details").forEach(x=>x.open=true)');no_duplicates()
  for name in ['dining','pickup','delivery','orders','active','kotSearch','reports','shift','audit','health','printHistory','menu','tables','new']:
   go(name);no_duplicates()
 # verify real form submission uses the dropdown values, not a duplicate control.
 pg.evaluate("lang='en'");go('expenses');pg.locator('#expense [name=name]').fill('Test expense');pg.locator('#expense [name=amount]').fill('25.50');pg.locator('#expense [name=method]').select_option('BANK');pg.locator('#expense [name=paymentStatus]').select_option('UNPAID');pg.locator('#expense button').first.click()
 pg.wait_for_function("calls.some(c=>c.action==='expense'&&c.method==='BANK'&&c.paymentStatus==='UNPAID'&&c.amount===2550)")
 # Essential grids remain functional.
 go('dining');pg.locator('[data-action=tableOpen][data-id=T1]').click();pg.locator('[data-action=add][data-id=I1]').click();pg.locator('#quickProductDialog .variant-tile').first.click();assert pg.evaluate('draft.items[0].qty')==1;pg.locator('#quickProductDialog [data-action=quickClose]').first.click()
 go('orders');assert pg.locator('.order-payment .payment-card').count()==3;pg.locator('[data-action=paymentMethod][data-id="o|BKASH"]').click();assert pg.locator('.order-payment .payment-card.chosen').count()==1 or pg.locator('.order-payment .payment-card[aria-pressed=true]').count()==1
 no_duplicates();assert not errors,errors
 b.close()
 print(f'PASS: {checks} dropdown selections across English/Bangla, global duplicate-trigger checks, expense save payload, table/product/payment grids.')
