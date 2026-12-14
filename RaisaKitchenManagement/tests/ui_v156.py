from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content('<meta name="viewport" content="width=device-width, initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0; window.allowed156=true; Native.notificationsAllowed=()=>window.allowed156;');pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');
 pg.evaluate("page='kitchenOps';kds152LogOpen=true;show();kds152LogOpen=true;show()")
 for allowed in [True,False,True,None]:
  result=pg.evaluate('''x=>{window.allowed156=x;let seen=[];for(let i=0;i<20;i++){show();let b=document.querySelector('.kds152 [data-action="notificationPermission"]');seen.push(b&&b.hidden)}return seen}''',allowed)
  assert len(result)==20 and all(x==(allowed is not False) for x in result),(allowed,result)
 print('PASS: 80 KDS redraws: allowed, denied, granted again, unknown; no visible prompt when granted/unknown')
 pg.evaluate("lang='en';state.discountSettings={percent:true,fixed:true,maxBps:2000,autoEnabled:true,autoBps:1000};draft=fresh();draft.type='DINE_IN';draft.table='T1';draft.items=[{line:'l',item:'I1',name:'Chicken Mandi',qty:2,price:65000,portion:'half',note:''}];page='new';show()")
 assert pg.evaluate('auto156Rate()')==1000 and pg.evaluate('draftDiscount(130000)')==13000
 pg.locator('[data-action=autoDiscount156]').click();assert pg.evaluate('auto156Rate()')==0 and pg.evaluate('draftDiscount(130000)')==0
 pg.locator('[data-action=autoDiscount156]').click();assert pg.evaluate('draftDiscount(130000)')==13000
 pg.evaluate("draft.revision=1;draft.autoDiscount=true;draft.discountBps=750;delete draft.autoDiscountOverride;state.discountSettings.autoBps=500;show()")
 assert pg.evaluate('draftDiscount(130000)')==9750
 print('PASS: new discount 10%, admin toggle off/on, previous order rate snapshot')
 pg.evaluate("page='settings';settingsOpen='discount';show()")
 assert pg.locator('#discountSettingsForm [name=autoEnabled]').is_checked()
 pg.evaluate("settingsOpen='menu';show()")
 assert pg.locator('[data-action=allPrice156]').count()==2
 assert pg.evaluate("(()=>{let r=session.role;session.role='WAITER';let ok=!actionAllowed('allPrice156','up')&&!actionAllowed('autoDiscount156','');session.role=r;return ok})()")
 print('PASS: Admin price controls and discount settings, non-admin action guard')
 print('JS errors:',errors);assert not errors; b.close()
