"""Actual UI in Chromium, legacy state mock; not Android device integration."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.evaluate("db.inventory={enabled:true,unavailable:{I1:{quarter:true}},pools:[{name:'Chicken',balance:0}]};db.navigation={order:['inventory','dining','menu'],opening:'inventory',home:{ADMIN:['inventory','dining']}};")
 pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.wait_for_function('session&&state.items.length>0');
 for role in ['ADMIN','MANAGER','CASHIER','WAITER','KITCHEN']:
  pg.evaluate("r=>{session.role=r;delete session.permissions;page='inventory';render()}",role)
  assert pg.evaluate("!pageAllowed('inventory')&&!pageAllowed('unknown')&&page!=='inventory'&&navConfig().opening==='dining'"),role
  pg.locator('[data-action=moreMenu]').click();dlg=pg.locator('#moreDialog');assert dlg.is_visible();assert dlg.locator('[data-id=inventory]').count()==0;assert 'Inventory' not in dlg.inner_text();assert dlg.locator('[data-id=menu]').count()==(1 if role in ('ADMIN','MANAGER') else 0),role
  pg.keyboard.press('Escape');dlg.wait_for(state='detached')
 pg.evaluate("session.role='ADMIN';delete session.permissions;page='menu';show()")
 assert pg.locator('#item').count()==1 and 'Inventory Configuration' not in pg.locator('#item').inner_text()
 pg.evaluate("page='dining';show()")
 assert pg.locator('[data-action=tableOpen]').count()>0
 assert pg.evaluate("calls.every(c=>!c.action.startsWith('stock')&&c.action!=='inventoryAlerts')")
 assert not errs,errs;b.close()
print('PASS: 5 role menus, obsolete saved page rejection, legacy navigation filtering, menu access, dining grid and no retired feature calls')
