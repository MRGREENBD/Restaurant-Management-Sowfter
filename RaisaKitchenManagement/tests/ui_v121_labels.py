"""Mock Native UI label regression: real Chromium layout and contrast, not Android runtime."""
from pathlib import Path
import ast, re
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
themes=['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']
def contrast(a,b):
 def lum(s):
  v=[int(x)/255 for x in re.findall(r'\d+',s)[:3]];v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v];return sum(x*y for x,y in zip(v,[.2126,.7152,.0722]))
 x,y=sorted([lum(a),lum(b)]);return (y+.05)/(x+.05)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':360,'height':800});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate("db.paymentSettings={CASH:true,BKASH:true,CARD:true};db.branding={software:'Raisa Kitchen Management Pro'};db.orders=[{id:'o',queue:'001',status:'ACTIVE',type:'PICKUP',owner:'u',currency:'BDT',total:28000,paid:0,created:Date.now(),revision:1,kitchen:'READY',items:[]}];");pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for()
 def page(k):
  pg.locator('[data-action=moreMenu]').click();pg.locator(f'#moreDialog [data-id={k}]').click()
 def check(selector, expected_min=1):
  values=pg.locator(selector).evaluate_all('''xs=>xs.filter(x=>x.getBoundingClientRect().width&&x.getBoundingClientRect().height&&!x.closest('[hidden]')&&!x.closest('button:disabled')).map(x=>{let c=getComputedStyle(x),p=x;while(p&&getComputedStyle(p).backgroundColor==='rgba(0, 0, 0, 0)')p=p.parentElement;return {label:x.innerText,fg:c.color,bg:getComputedStyle(p||document.body).backgroundColor,fit:x.scrollWidth<=x.clientWidth+2||c.display==='inline',wrap:c.wordBreak}})''')
  assert len(values)>=expected_min,(selector,len(values));
  for v in values:
   assert contrast(v['fg'],v['bg'])>=4.49,(selector,v)
   assert v['fit'],(selector,v)
   assert v['wrap']!='break-all',(selector,v)
  return len(values)
 count=0;matrix=0
 for language in ['en','bn']:
  pg.evaluate('(v)=>{lang=v;render()}',language)
  page('orders');pg.locator('[data-action=paymentMethod][data-id="o|CASH"]').click()
  for w in [320,390,720]:
   pg.set_viewport_size({'width':w,'height':800})
   for f in ['100','160']:
    pg.evaluate('(v)=>document.documentElement.dataset.font=v',f)
    for theme in themes:
     pg.evaluate('(v)=>document.documentElement.dataset.theme=v',theme)
     count+=check('.order-payment .payment-card strong',3)
     count+=check('.order-payment .cash-presets button',6)
     count+=check('.order-payment .payment-actions .button-label',3)
     count+=check('.order-payment label',1)
     assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
     matrix+=1
 # settings navigation and theme-picker labels; selected state must be paired with its own foreground.
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("lang='en';document.documentElement.dataset.font='160';render()")
 page('settings');pg.evaluate('document.querySelectorAll("#main details").forEach(x=>x.open=true)')
 for theme in themes:
  pg.evaluate('(v)=>document.documentElement.dataset.theme=v',theme)
  count+=check('.settings-group>summary strong',10)
  count+=check('.theme-swatches .swatch-label',10)
 pg.evaluate('openTheme()');pg.locator('dialog.appearance-dialog').wait_for();pg.locator('dialog.appearance-dialog [data-id=royal]').click();pg.wait_for_function("document.querySelector('dialog.appearance-dialog [data-id=royal] .swatch-label')?.textContent.endsWith('✓')");pg.locator('dialog.appearance-dialog [data-action=themeClose]').click()
 pg.evaluate('moreMenu()');pg.locator('#moreDialog').wait_for()
 for theme in themes:
  pg.evaluate('(v)=>document.documentElement.dataset.theme=v',theme);count+=check('#moreDialog .nav-label',10)
 pg.locator('#moreDialog [data-action=quickClose]').click()
 page('dining');pg.locator('[data-action=tableOpen][data-id=T1]').click();pg.locator('[data-action=add][data-id=I1]').click();pg.locator('#quickProductDialog').wait_for()
 for theme in themes:
  pg.evaluate('(v)=>document.documentElement.dataset.theme=v',theme)
  count+=check('#quickProductDialog .variant-tile strong',3);count+=check('#quickProductDialog .variant-tile small',3)
 pg.locator('#quickProductDialog [data-action=quickClose]').first.click();pg.evaluate('openDiscount()');pg.locator('#discountDialog').wait_for()
 for theme in themes:
  pg.evaluate('(v)=>document.documentElement.dataset.theme=v',theme);count+=check('#discountDialog .variant-grid button',8)
 pg.locator('#discountDialog [data-action=quickClose]').click();assert not errors,errors
 b.close()
print(f'PASS: {matrix} payment label configurations (2 languages × 3 widths × 2 text sizes × 10 themes); {count} rendered label checks including settings, theme, navigation, size and discount dialogs.')
