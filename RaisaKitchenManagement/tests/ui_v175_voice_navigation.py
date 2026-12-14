"""Voice shortcut migration: Chromium with mock native bridge, no Android audio."""
from pathlib import Path
import ast, os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
mock=next(ast.literal_eval(x.value) for x in ast.parse(Path(__file__).with_name('ui_smoke.py').read_text()).body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("case 'state':", "case 'voice174':r={ok:true,config:{enabled:true,ptt:true,ringtone:true},canCall:session.role==='ADMIN',users:[],call:{},history:[]};break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0; Native.notificationsAllowed=()=>true; Native.alerts165Available=()=>true');pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');count=0
 for style in ['MINIMAL','CLASSIC']:
  for lng in ['en','bn']:
   for theme in ['light','emerald']:
    for width in [320,390,768,1280]:
     pg.set_viewport_size({'width':width,'height':844});pg.evaluate('''([h,l,t])=>{session.role='ADMIN';state.presentation={headerStyle:h};db.presentation=state.presentation;lang=l;theme=t;page='dining';headerPanel='';voiceReset174();render()}''',[style,lng,theme]);pg.locator('[data-action=moreMenu]').first.click();tile=pg.locator('[data-v174=open]');assert tile.count()==1 and tile.is_visible(),(style,lng,theme,width)
     assert tile.evaluate('n=>n.scrollWidth<=n.clientWidth+2'),(style,lng,theme,width)
     if style=='MINIMAL':
      search=pg.locator('[data-page-search146]');search.fill('no matching page zzz');assert not tile.is_visible();search.fill('Voice' if lng=='en' else 'ভয়েস');assert tile.is_visible();search.fill('')
     if (style,lng,theme,width)==('MINIMAL','en','emerald',390):pg.locator('#smartHeaderPanel').screenshot(path=os.environ.get('RAISA_SCREEN_DIR','/mnt/data/work175')+'/voice-menu.png')
     tile.click();pg.wait_for_function("voice174.open&&voice174.view==='settings'&&!!document.getElementById('voiceSettings174')");assert not pg.locator('[data-v174=open]').is_visible();assert pg.locator('[data-v174=view][data-v174-id=users]').is_visible();pg.locator('[data-v174=view][data-v174-id=users]').click();assert pg.evaluate("voice174.view==='users'");pg.locator('[data-v174=close]').click();assert not pg.locator('.v174-panel').is_visible();count+=1
 # General settings no longer has the legacy entry.
 pg.evaluate("session.role='ADMIN';page='settings';render();show()");assert pg.locator('[data-v174=voiceSettings]').count()==0
 # Non-admin can open the receiver hub but cannot access the settings tab.
 for role in ['MANAGER','CASHIER','WAITER','KITCHEN','DRIVER']:
  for style in ['CLASSIC','MINIMAL']:
   pg.evaluate('''([r,h])=>{session.role=r;delete session.permissions;state.presentation={headerStyle:h};db.presentation=state.presentation;page=preferredPage();headerPanel='';voiceReset174();render()}''',[role,style]);pg.locator('[data-action=moreMenu]').first.click();pg.locator('[data-v174=open]').click();pg.wait_for_function("voice174.open&&voice174.view==='users'");assert pg.locator('[data-v174=view][data-v174-id=settings]').count()==0;pg.locator('[data-v174=close]').click()
 pg.evaluate("session.role='MENU_DISPLAY';headerPanel='pages'");assert not pg.evaluate('voiceEligible174()');assert 'data-v174="open"' not in pg.evaluate('smartPanelContent()');assert not errors,errors;b.close()
 print(f'PASS {count} admin menu/layout combinations (Classic/Smart, Bengali/English, Light/Dark, 4 widths), search, direct settings, Users tab, 10 staff-role menu checks, menu-display exclusion, removed legacy settings entry.')
