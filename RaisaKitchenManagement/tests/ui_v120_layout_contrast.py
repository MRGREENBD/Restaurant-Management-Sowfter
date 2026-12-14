"""Regression of reported Cash flex collision and unreadable size cards (mock Native bridge)."""
from pathlib import Path
import ast, re
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
themes=['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']
def contrast(fg,bg):
 def lum(s):
  v=[int(x)/255 for x in re.findall(r'\d+',s)[:3]];v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v];return sum(x*y for x,y in zip(v,[.2126,.7152,.0722]))
 x,y=sorted([lum(fg),lum(bg)]);return (y+.05)/(x+.05)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':360,'height':800});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('dialog',lambda d:d.accept());pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate("db.paymentSettings={CASH:true,BKASH:true,CARD:true};db.branding={software:'Raisa Kitchen Management Pro'};db.orders=[{id:'o',queue:'001',status:'ACTIVE',type:'PICKUP',owner:'u',currency:'BDT',total:28000,paid:0,created:Date.now(),revision:1,kitchen:'READY',items:[]}];");pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for()
 def nav(k):
  pg.locator('[data-action=moreMenu]').click();pg.locator(f'#moreDialog [data-id={k}]').click()
 nav('orders');pg.locator('[data-action=paymentMethod][data-id="o|CASH"]').click()
 for width in [320,360,390,412,720]:
  pg.set_viewport_size({'width':width,'height':800})
  for font in [80,100,130,160]:
   pg.evaluate('(v)=>document.documentElement.dataset.font=v',str(font))
   for theme in themes:
    pg.evaluate('(v)=>document.documentElement.dataset.theme=v',theme)
    v=pg.evaluate('''()=>{const s=document.querySelector('.order-payment'),g=s.querySelector('.cash-presets'),p=s.querySelector('.payment-actions'),f=s.querySelector('[data-tender]'),cs=[...g.children],ps=[...p.children],r=e=>e.getBoundingClientRect();return {three:Math.abs(r(cs[0]).top-r(cs[2]).top)<1&&Math.abs(r(cs[3]).top-r(cs[5]).top)<1&&r(cs[3]).top>=r(cs[0]).bottom,full:Math.abs(r(f).width-r(g).width)<2,below:r(p).top>=r(s.querySelector('[data-change]')).bottom,stack:ps.every((x,i)=>Math.abs(r(x).width-r(p).width)<2&&(!i||r(x).top>=r(ps[i-1]).bottom)) && ps[0].children.length===2 && ps[1].children.length===3,noWrap:cs.every(x=>getComputedStyle(x).whiteSpace==='nowrap'&&x.scrollWidth<=x.clientWidth+1),noScroll:document.documentElement.scrollWidth<=innerWidth+1}}''')
    assert all(v.values()),(width,font,theme,v)
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("document.documentElement.dataset.font='100';document.documentElement.dataset.theme='emerald'");pg.locator('[data-action=cashPreset][data-id="o|500"]').click();assert pg.locator('[data-tender=o]').input_value()=='500';assert pg.locator('[data-action=cashPreset][data-id="o|500"]').get_attribute('aria-pressed')=='true';assert '220.00' in pg.locator('[data-change=o]').inner_text();pg.locator('[data-action=cashPreset][data-id="o|exact"]').click();assert pg.locator('[data-tender=o]').input_value()=='280.00';assert pg.locator('[data-action=cashPreset][data-id="o|500"]').get_attribute('aria-pressed')=='false'
 for method in ['BKASH','CARD']:
  pg.locator(f'[data-action=paymentMethod][data-id="o|{method}"]').click();assert pg.locator('.cash-presets').is_hidden();assert pg.locator('[data-tender=o]').is_hidden();assert pg.locator('[data-pay-ref=o]').is_visible()==(method=='BKASH')
 nav('dining');pg.locator('[data-action=tableOpen][data-id=T1]').click();pg.locator('[data-action=add][data-id=I1]').click()
 for theme in themes:
  pg.evaluate('(v)=>document.documentElement.dataset.theme=v',theme)
  for selected in [False,True]:
   pg.locator('#quickProductDialog .variant-tile').first.evaluate('(x,v)=>x.classList.toggle("chosen",v)',selected)
   pairs=pg.locator('#quickProductDialog .variant-tile').evaluate_all('''xs=>xs.flatMap(x=>[...x.querySelectorAll('strong,.variant-price,small')].map(t=>[getComputedStyle(t).color,getComputedStyle(x).backgroundColor]))''')
   assert all(contrast(*pair)>=4.5 for pair in pairs),(theme,selected,pairs)
 for color in ['#ffffff','#000000','#808080','#ffcc00','#cc2277']:
  pg.evaluate('(v)=>{customColor=v;applyCustom()}',color)
  pairs=pg.locator('#quickProductDialog .variant-tile.chosen').evaluate_all('''xs=>xs.flatMap(x=>[...x.querySelectorAll('strong,.variant-price,small')].map(t=>[getComputedStyle(t).color,getComputedStyle(x).backgroundColor]))''')
  assert pairs and all(contrast(*pair)>=4.5 for pair in pairs),(color,pairs)
 pg.evaluate("customColor='';applyCustom();document.documentElement.dataset.theme='emerald'")
 pg.locator('#quickProductDialog .variant-tile').first.click();pg.locator('#quickProductDialog .variant-tile').first.click();assert pg.locator('#quickProductDialog .variant-tile').first.locator('.variant-quantity').inner_text()=='2';assert not errors,errors
 b.close()
print('PASS: 200 payment layout combinations (5 widths × 4 font sizes × 10 themes), full-width action grid rows, no wrapping/overflow, exact and change calculations, noncash visibility, 10-theme selected/unselected size text contrast >=4.5:1, 5 custom colors, repeated taps (mock Native bridge).')
