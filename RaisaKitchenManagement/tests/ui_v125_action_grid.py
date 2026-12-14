"""Option C layout, real Chromium with mocked native bridge, not an APK test."""
from pathlib import Path
import ast, re, os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'light'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
def contrast(a,b):
 def lum(s):
  v=[int(x)/255 for x in re.findall(r'\d+',s)[:3]];v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v];return sum(x*y for x,y in zip(v,[.2126,.7152,.0722]))
 x,y=sorted([lum(a),lum(b)]);return (y+.05)/(x+.05)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(6000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.evaluate("db.paymentSettings={CASH:true,BKASH:true,CARD:true};db.orders=[{id:'o',queue:'001',status:'ACTIVE',type:'PICKUP',owner:'u',currency:'BDT',total:603000,paid:0,created:Date.now(),revision:1,kitchen:'READY',items:[]}];");pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.locator('[data-action=moreMenu]').click();pg.locator('#moreDialog [data-id=orders]').click()
 pg.evaluate("state.receiptSettings={defaultMode:'NO_PRINT'};show()")
 assert pg.locator('.payment-primary-grid button').evaluate_all('xs=>xs.map(x=>x.dataset.action)')==['pay','payPrint']
 assert pg.locator('.payment-secondary-grid button').evaluate_all('xs=>xs.map(x=>x.dataset.action)')==['partial','equalSplit','cancel']
 if os.getenv('RAISA_PREVIEW'):pg.locator('.order-payment').screenshot(path=os.environ['RAISA_PREVIEW'])
 checks=0
 for language in ['en','bn']:
  pg.evaluate('v=>{lang=v;show()}',language)
  for width in [320,360,390,412,720]:
   pg.set_viewport_size({'width':width,'height':844})
   for font in [80,100,130,160]:
    pg.evaluate('v=>document.documentElement.dataset.font=v',str(font))
    for theme in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
     pg.evaluate('v=>document.documentElement.dataset.theme=v',theme)
     r=pg.locator('.order-payment').evaluate('''s=>{let a=[...s.querySelectorAll('.payment-primary-grid button')],b=[...s.querySelectorAll('.payment-secondary-grid button')],r=x=>x.getBoundingClientRect(),pairs=[...a,...b].map(x=>{let label=x.querySelector('.button-label'),icon=x.querySelector('svg');return [getComputedStyle(label).color,getComputedStyle(x).backgroundColor,r(x).height>=48&&x.scrollWidth<=x.clientWidth+1&&label.scrollWidth<=label.clientWidth+1&&r(icon).bottom<=r(label).top+1&&r(label).bottom<=r(x).bottom+1]});return {pairs,layout:a.length===2&&b.length===3&&Math.abs(r(a[0]).top-r(a[1]).top)<1&&Math.abs(r(b[0]).top-r(b[2]).top)<1&&r(b[0]).top>=r(a[0]).bottom&&r(a[0]).top>=r(s.querySelector('.payment-grid')).bottom&&document.documentElement.scrollWidth<=innerWidth+1}}''')
     assert r['layout'] and all(v[2] and contrast(v[0],v[1])>=4.5 for v in r['pairs']),(language,width,font,theme,r)
     checks+=1
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("lang='en';document.documentElement.dataset.font='100';document.documentElement.dataset.theme='light';show()")
 for m in ['CASH','BKASH','CARD']:
  pg.locator(f'[data-action=paymentMethod][data-id="o|{m}"]').click()
  assert pg.locator('[data-tender=o]').is_visible()==(m=='CASH')
  assert pg.locator('[data-pay-ref=o]').is_visible()==(m=='BKASH')
  assert pg.locator('.cash-presets').is_visible()==(m=='CASH')
  assert pg.locator('.payment-actions').evaluate("x=>x.getBoundingClientRect().top>=document.querySelector('.cash-tender').getBoundingClientRect().bottom-1")
 # Same handlers and permission gates: actual clicks on split/cancel dialogs.
 for action in ['partial','equalSplit','cancel']:
  pg.locator(f'.payment-actions [data-action={action}]').click();pg.locator('#financeDialog').wait_for();pg.locator('#financeDialog [data-action=quickClose]').first.click()
 pg.evaluate("state.receiptSettings.defaultMode='PRINT';show()")
 assert pg.locator('.payment-primary-grid button').first.get_attribute('data-action')=='payPrint'
 assert pg.locator('.payment-primary-grid button').first.evaluate("x=>x.classList.contains('preferred-action')")
 pg.evaluate("state.orders[0].paid=100;show()")
 assert pg.locator('.payment-actions [data-action=cancel]').count()==0
 assert pg.locator('.payment-secondary-grid button').count()==2
 assert not errors,errors
 b.close()
print(f'PASS: {checks} Option C layout/contrast configurations (2 languages, 5 widths, 4 font sizes, 10 themes), 2+3 tiles, minimum 48px height, Cash/bKash/Card controls, finance dialog actions, print preference and cancellation visibility (mock bridge).')
