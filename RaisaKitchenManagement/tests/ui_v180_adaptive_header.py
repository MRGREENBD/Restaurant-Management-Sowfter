"""Adaptive header tests using production assets and mock Native bridge."""
import ast, os
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
mock=next(ast.literal_eval(x.value) for x in ast.parse(Path(__file__).with_name('ui_smoke.py').read_text()).body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); pg=b.new_page(viewport={'width':390,'height':844}); errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy')
 ids=['dining','pickup','delivery','active','kitchenOps','kotSearch']
 configure='''([role,ids,lng,th,mode,style])=>{session.role=role;session.name=role==='WAITER'?'wai':role.toLowerCase();delete session.permissions;lang=lng;theme=th;state.presentation={headerStyle:style,headerMode:mode,compactApp:true};state.active159={tabs:Object.fromEntries(['dining','pickup','delivery','active','kitchenOps','kotSearch'].map(id=>[id,ids.includes(id)]))};headerPanel='';smartFolded=false;page=preferredPage();render();window.scrollTo(0,0)}'''
 verify='''()=>{const nav=document.querySelector('nav.smart-nav');const expected=smartTabs().map(x=>x[0]);const actual=[...nav.querySelectorAll('[data-action=nav]')].map(x=>x.dataset.id);const rows=[...nav.querySelectorAll('.smart-row180')].map(r=>{const b=[...r.querySelectorAll('button')].map(n=>n.getBoundingClientRect());const rect=r.getBoundingClientRect();return {n:b.length,ok:b.every(x=>Math.abs(x.top-b[0].top)<2&&Math.abs(x.width-b[0].width)<2)&&Math.abs(b[0].left-rect.left)<2&&Math.abs(b.at(-1).right-rect.right)<2&&b.every(x=>x.left>=-1&&x.right<=innerWidth+1)}});return {expected,actual,rows,hidden:getComputedStyle(nav).display==='none',allowed:actual.every(pageAllowed)}}'''
 def check(expected=None):
  r=pg.evaluate(verify); assert r['expected']==r['actual'] and r['allowed'],r
  assert all(x['ok'] for x in r['rows']),r
  if expected is not None: assert [x['n'] for x in r['rows']]==expected,r
  assert r['hidden']==(not r['actual']),r
 sizes={0:[],1:[1],2:[2],3:[3],4:[2,2],5:[3,2],6:[3,3]}; count=0
 for w in [320,360,390,768,1280]:
  pg.set_viewport_size({'width':w,'height':844})
  for lng in ['en','bn']:
   for th in ['light','emerald']:
    for n in range(1,7):
     selected=['dining','active'] if n==2 else ids[:n];pg.evaluate(configure,['ADMIN',selected,lng,th,'MANUAL','MINIMAL']);check(sizes[n]);count+=1
 print('PASS',count,'adaptive header width/language/theme/count checks')
 pg.set_viewport_size({'width':390,'height':844})
 for mask in range(64):
  selected=[id for i,id in enumerate(ids) if mask&(1<<i)];pg.evaluate(configure,['ADMIN',selected,'en','light','AUTO','MINIMAL']);check(sizes[len(selected)])
 print('PASS 64 visibility subsets, including zero and non-adjacent tabs')
 for role in ['ADMIN','MANAGER','CASHIER','WAITER','KITCHEN','DRIVER']:
  for mode in ['AUTO','MANUAL','SEMI']:
   pg.evaluate(configure,[role,ids,'en','light',mode,'MINIMAL']);check();pg.evaluate('setSmartFold(true)');check();pg.evaluate('setSmartFold(false)');check()
 print('PASS 54 role/mode/folded-state checks')
 pg.evaluate(configure,['WAITER',['dining','active'],'en','light','MANUAL','MINIMAL']);check([2]);assert pg.evaluate('smartTabs().map(x=>x[0])')==['dining','active'];pg.locator('nav [data-id=active]').click();assert pg.evaluate("page==='active'");pg.locator('nav [data-id=dining]').click();assert pg.evaluate("page==='dining'")
 pg.locator('nav [data-id=active]').focus();pg.evaluate("state.active159.tabs.dining=false;updateNavigation()");check([1]);assert pg.locator('nav [data-id=active]').evaluate('x=>x===document.activeElement');pg.evaluate('state.active159.tabs.dining=true;updateNavigation()');check([2])
 pg.evaluate(configure,['WAITER',ids,'en','light','MANUAL','CLASSIC']);assert pg.locator('nav .smart-row180').count()==0;assert pg.evaluate("[...document.querySelectorAll('nav [data-action=nav]')].every(b=>pageAllowed(b.dataset.id))")
 pg.evaluate(configure,['WAITER',['dining','active'],'en','light','MANUAL','MINIMAL']);pg.evaluate("page='active';show();window.scrollTo(0,0)");pg.locator('nav.smart-nav').screenshot(path=os.environ.get('RAISA_SCREEN_DIR','/tmp')+'/adaptive-header.png');assert not errors,errors;b.close()
 print('PASS waiter navigation, focus retention, live visibility update and classic permission preservation')
