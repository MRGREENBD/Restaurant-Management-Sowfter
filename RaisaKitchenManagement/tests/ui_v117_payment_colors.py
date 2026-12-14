from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
colors={'CASH':'rgb(22, 101, 52)','BKASH':'rgb(190, 24, 93)','CARD':'rgb(30, 64, 175)'}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)));pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate("db.paymentSettings={CASH:true,BKASH:true,CARD:true};db.orders=[{id:'o',queue:'001',status:'ACTIVE',type:'PICKUP',owner:'u',currency:'BDT',total:85000,paid:0,created:Date.now(),revision:1,kitchen:'READY',items:[]}];");pg.evaluate((root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.locator('[data-action=moreMenu]').click();pg.locator('#moreDialog [data-id=orders]').click()
 def check(button, group, method):
  button.click();pg.wait_for_timeout(110);assert button.get_attribute('aria-pressed')=='true'
  assert pg.locator(group+'[aria-pressed=true]').count()==1
  assert button.evaluate('(b)=>getComputedStyle(b).backgroundColor')==colors[method],(method,button.evaluate('(b)=>getComputedStyle(b).backgroundColor'))
  assert button.evaluate('(b)=>getComputedStyle(b).color')=='rgb(255, 255, 255)';assert '✓' in button.evaluate('(b)=>getComputedStyle(b,"::after").content')
 for theme in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
  pg.evaluate('(v)=>{document.documentElement.dataset.theme=v;document.documentElement.style.setProperty("--custom-accent","#ff00ff");document.documentElement.style.setProperty("--custom-ink","#000000")}',theme)
  for method in colors:check(pg.locator(f'[data-action=paymentMethod][data-id="o|{method}"]'),'[data-action=paymentMethod]',method)
  assert pg.locator('[data-payment=o]').input_value()=='CARD'
 pg.locator('[data-action=equalSplit][data-id=o]').click();pg.locator('#financeDialog').wait_for()
 for method in colors:check(pg.locator(f'[data-fin-method={method}]'),'[data-fin-method]',method)
 pg.locator('[data-fin-method=CASH]').click();pg.locator('#financeTender').fill('500');pg.locator('[data-fin-method=BKASH]').click();pg.locator('#financeRef').fill('old');pg.locator('[data-fin-method=CARD]').click();assert pg.locator('#financeRef').input_value()=='';assert pg.locator('#financeTender').input_value()==''
 assert not errors,errors;b.close()
print('PASS: computed payment colors, white text and checkmarks in all 10 themes, custom accent override, split method selection and stale input clearing (Chromium mock bridge)')
