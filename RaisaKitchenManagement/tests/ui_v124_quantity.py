"""Option A product quantity circles, using Chromium with mock Native bridge."""
import ast, re, os
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
def contrast(a,b):
 def lum(s):
  v=[int(x)/255 for x in re.findall(r'\d+',s)[:3]];v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v];return sum(x*y for x,y in zip(v,[.2126,.7152,.0722]))
 x,y=sorted([lum(a),lum(b)]);return (y+.05)/(x+.05)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(6000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate("db.items.push({id:'I2',name:'Alfaham Mandi',category:'C1',currency:'BDT',available:true,quarter:15000,half:30000,full:60000});db.items.push({id:'I3',name:'Water',category:'C1',currency:'BDT',available:true,variants:[{name:'500ml',price:2000,enabled:true}]});");pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.locator('[data-action=moreMenu]').click();pg.locator('#moreDialog [data-id=dining]').click();pg.locator('[data-action=tableOpen][data-id=T1]').click()
 def open_product(id='I2'):pg.locator(f'[data-action=add][data-id={id}]').click();pg.locator('#quickProductDialog').wait_for()
 def close():pg.locator('#quickProductDialog .quick-body [data-action=quickClose]').click();pg.locator('#quickProductDialog').wait_for(state='detached')
 def counts():return pg.locator('#quickProductDialog .variant-quantity').all_text_contents()
 def tap(v):pg.locator(f'#quickProductDialog [data-id={v}]').click()
 open_product();assert counts()==['0','0','0'];tap('full');tap('full');tap('full');assert counts()==['0','0','3'];assert pg.locator('#quickProductDialog [data-id=full]').get_attribute('aria-label').endswith('In basket: 3');assert pg.locator('#quickProductDialog [data-id=full]').get_attribute('aria-pressed')=='true';assert pg.locator('#quickProductDialog .variant-helper').all_text_contents()==[' In basket']*3
 if os.getenv('RAISA_PREVIEW'):pg.locator('#quickProductDialog').screenshot(path=os.environ['RAISA_PREVIEW'])
 close();open_product();assert counts()==['0','0','3'];tap('quarter');tap('half');assert counts()==['1','1','3'];close()
 # Real basket quantity edit, then reopen and verify badge recomputed from draft.
 pg.locator('[data-qty]').first.fill('7');pg.locator('[data-qty]').first.press('Tab');open_product();assert counts()==['1','1','7'];close()
 # Product counters isolated; single-size product still directly adds.
 open_product('I1');assert counts()==['0','0','0'];close();pg.locator('[data-action=add][data-id=I3]').click();assert pg.locator('#quickProductDialog').count()==0
 open_product();assert counts()==['1','1','7']
 # Keep one empty, one selected and a two-digit quantity across layout tests.
 pg.evaluate("draft.items=draft.items.filter(x=>!(x.item==='I2'&&x.portion==='quarter'));draft.items.find(x=>x.item==='I2'&&x.portion==='full').qty=99;drawQuickVariants(document.querySelector('#quickProductDialog'),state.items.find(x=>x.id==='I2'))")
 assert counts()==['0','1','99'];checks=0
 for language in ['en','bn']:
  pg.evaluate("v=>{lang=v;drawQuickVariants(document.querySelector('#quickProductDialog'),state.items.find(x=>x.id==='I2'))}",language)
  for width in [320,390,720]:
   pg.set_viewport_size({'width':width,'height':844})
   for font in [80,100,130,160]:
    pg.evaluate('v=>document.documentElement.dataset.font=v',str(font))
    for theme in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
     pg.evaluate('v=>document.documentElement.dataset.theme=v',theme)
     results=pg.locator('#quickProductDialog .variant-tile').evaluate_all('''xs=>xs.map(x=>{let q=x.querySelector('.variant-quantity'),r=x.getBoundingClientRect(),a=q.getBoundingClientRect(),s=x.querySelector('strong').getBoundingClientRect(),h=x.querySelector('small'),hs=h.getBoundingClientRect(),price=x.querySelector('.variant-price').getBoundingClientRect();return {fg:getComputedStyle(q).color,bg:getComputedStyle(q).backgroundColor,round:Math.abs(a.width-a.height)<1,corner:a.left>=r.left&&a.left-r.left<18&&a.top-r.top<18,nonoverlap:a.bottom<=s.top+1&&price.bottom<=hs.top+1,inside:a.right<=r.right+1&&hs.right<=r.right+1&&hs.bottom<=r.bottom+1,fit:q.scrollWidth<=q.clientWidth+1&&x.scrollWidth<=x.clientWidth+1,small:parseFloat(getComputedStyle(h).fontSize)<parseFloat(getComputedStyle(x.querySelector('strong')).fontSize)}})''')
     for v in results:
      assert contrast(v.pop('fg'),v.pop('bg'))>=4.5,(language,width,font,theme,v)
      assert all(v.values()),(language,width,font,theme,v)
     checks+=1
 # Custom palette uses independent badge colors.
 for color in ['#ffffff','#000000','#808080','#ffcc00','#cc2277']:
  pg.evaluate('v=>{customColor=v;applyCustom()}',color)
  pairs=pg.locator('.variant-quantity').evaluate_all('xs=>xs.map(x=>[getComputedStyle(x).color,getComputedStyle(x).backgroundColor])')
  assert all(contrast(*v)>=4.5 for v in pairs)
 assert not errors,errors;b.close()
 print(f'PASS: {checks} product popup configurations, top-left circular placement, no overlaps, helper font, badge contrast >=4.5:1, 5 custom colors, counts 0/1/3/7/99, reopen, basket edit, product isolation, single-size add (mock Native bridge).')
