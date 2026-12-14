"""Regression: driver management menu-only, real UI in Chromium with mock Native bridge."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'light'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
mock=mock.replace("case 'pending':", "case 'driverReport':r={ok:true,rows:[],requests:[]};break;case 'pending':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.evaluate("db.driverRequestCount=2;db.navigation={order:['driverOps','dining','delivery'],opening:'driverOps',home:{ADMIN:['driverOps','dining','delivery'],MANAGER:['driverOps','delivery'],CASHIER:['driverOps','delivery']}}")
 pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy&&state.items.length>0');
 for role in ['ADMIN','MANAGER','CASHIER','WAITER','KITCHEN','DRIVER']:
  pg.evaluate("r=>{session.role=r;delete session.permissions;page=preferredPage();render()}",role)
  assert pg.locator('nav [data-id=driverOps]').count()==0,role
  assert pg.evaluate("!navConfig().order.includes('driverOps')&&navConfig().opening!=='driverOps'"),role
  assert pg.locator('nav [data-id=driver]').count()==int(role=='DRIVER'),role
  pg.locator('[data-action=moreMenu]').click();dlg=pg.locator('#moreDialog');assert dlg.is_visible();tile=dlg.locator('[data-id=driverOps]');assert tile.count()==int(role in ['ADMIN','MANAGER','CASHIER']),role
  if tile.count():
   assert '(2)' in tile.inner_text();tile.click();pg.wait_for_function("page==='driverOps'&&!busy");assert pg.locator('#moreDialog').count()==0;assert pg.locator('nav [data-id=driverOps]').count()==0;assert pg.evaluate("calls.some(c=>c.action==='driverReport')")
  else: pg.keyboard.press('Escape');dlg.wait_for(state='detached')
 pg.evaluate("session.role='ADMIN';delete session.permissions;state.navigation={};page='dining';render()")
 count=0
 for th in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
  for w,h,f in [(320,568,160),(390,844,100),(1024,640,100)]:
   pg.set_viewport_size({'width':w,'height':h});pg.evaluate('([v,f])=>{theme=v;document.documentElement.dataset.theme=v;document.documentElement.dataset.font=f;render()}',[th,str(f)])
   pg.locator('[data-action=moreMenu]').click();dlg=pg.locator('#moreDialog');tile=dlg.locator('[data-id=driverOps]');body=dlg.locator('.quick-body');head=dlg.locator('.quick-dialog-head');y=head.bounding_box()['y'];tile.scroll_into_view_if_needed();
   assert dlg.evaluate('e=>{let r=e.getBoundingClientRect();return r.top>=-1&&r.bottom<=innerHeight+1&&r.left>=-1&&r.right<=innerWidth+1}'),(th,w,h)
   assert body.evaluate('e=>e.scrollWidth<=e.clientWidth+1'),(th,w,h)
   assert abs(head.bounding_box()['y']-y)<2,(th,w,h)
   assert tile.evaluate('e=>{let r=e.getBoundingClientRect(),b=e.closest(".quick-body").getBoundingClientRect();return r.bottom<=b.bottom+1&&r.top>=b.top-1}'),(th,w,h)
   tile.click();pg.wait_for_function("page==='driverOps'&&!busy");assert pg.locator('nav [data-id=driverOps]').count()==0;count+=1
 pg.evaluate("session.role='CASHIER';delete session.permissions;session.permissions={DELIVERY:false};page='dining';render()")
 assert not pg.evaluate("pageAllowed('driverOps')");pg.locator('[data-action=moreMenu]').click();assert pg.locator('#moreDialog [data-id=driverOps]').count()==0;pg.keyboard.press('Escape')
 pg.evaluate("session.role='ADMIN';delete session.permissions;page='dining';render();navCollapsed=true;updateNavigation()")
 assert pg.locator('nav [data-action=nav]').count()==0
 assert pg.evaluate("!fulfillmentButtons({type:'DELIVERY',status:'ACTIVE',driver:'D',fulfillment:'DELIVERED'}).includes('data-id=\"driverOps\"')")
 assert not errs,errs;b.close()
 print(f'PASS: six roles, permission revocation, legacy navigation settings, menu-only access, report opening, collapsed nav, no order shortcut, {count} scrollable menu layouts (mock Native bridge)')
