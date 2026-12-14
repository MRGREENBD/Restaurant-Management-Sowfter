from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text()); mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<meta name="viewport" content="width=device-width, initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');
 pg.evaluate("theme='emerald';lang='en';state.tables=[{id:'T8',name:'Table 8',seats:4}];draft=fresh();draft.type='DINE_IN';draft.table='T8';page='new';show();")
 for w in [320,360,390,600,768,1280]:
  pg.set_viewport_size({'width':w,'height':844})
  for lang in ['en','bn']:
   for fs in [100,140]:
    pg.evaluate('([l,f])=>{lang=l;fontScale=f;show()}',[lang,fs]); assert pg.locator('.new159-toolbar').count()==1
    assert pg.evaluate('''()=>{let a=document.querySelector('.new159-actions'),r=a.getBoundingClientRect(),b=[...a.children].map(x=>x.getBoundingClientRect());let t=document.querySelector('.new159-table'),g=[...t.children].map(x=>x.getBoundingClientRect());return b.length===2&&Math.abs(b[0].height-b[1].height)<2&&b.every(x=>x.left>=r.left-1&&x.right<=r.right+1)&&g.every(x=>x.width>0)&&g[0].right<=g[1].left+1||b.length===2&&g[0].bottom<=g[1].top+1}'''),(w,lang,fs)
 pg.evaluate("lang='en';fontScale=100;page='active';state.orders=[{id:'o1',queue:'108',type:'DINE_IN',tableName:'Table 8',status:'ACTIVE',kitchen:'QUEUED',total:130000,paid:0,currency:'BDT',created:Date.now(),items:[{name:'Chicken Mandi',qty:2,price:65000,portion:'half'}]}];state.active159={actions:{DINE_IN:{bill:false,request:false,payment:false}},tabs:{pickup:false},view:'ICON',columns:3};show();")
 assert pg.locator('#main [data-action=bill]').count()==0
 assert pg.locator('#main [data-action=billRequest]').count()==0
 assert pg.locator('#main .order-payment').count()==0
 assert pg.locator('.nav-id-pickup').count()==0
 pg.evaluate("state.active159={};show()")
 assert pg.locator('#main [data-action=bill]').count()==1
 assert pg.locator('#main .order-payment').count()==1
 pg.evaluate("page='settings';settingsOpen='backup';show()")
 assert pg.locator('[data-id=restoreFULL]').count()==1
 assert pg.locator('[data-id=restoreSETTINGS]').count()==1
 assert pg.locator('[data-id=resetFACTORY]').count()==1
 print('PASS: 24 new-order layouts (6 widths x 2 languages x 2 font sizes), action visibility, payment, home tab, backup center');print('JS errors:',errors);assert not errors
 b.close()
