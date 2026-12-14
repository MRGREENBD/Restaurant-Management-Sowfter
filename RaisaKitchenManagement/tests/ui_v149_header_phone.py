"""Real asset UI, mock Native bridge: header modes and phone policy."""
from pathlib import Path
import ast, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'").replace("case 'state':","case 'presentationSettings':db.presentation={...q};break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(4500);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.evaluate("db.tables=Array.from({length:80},(_,i)=>({id:'T'+(i+1),name:'Table '+(i+1),seats:4}));db.presentation={unifiedLayout:'D',headerStyle:'MINIMAL',headerMode:'AUTO'};")
 pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.wait_for_function('session&&!busy&&state.tables.length===80');pg.evaluate("page='dining';render();window.scrollTo(0,0)")
 def mode(m):pg.evaluate("m=>{state.presentation.headerMode=m;smartScrollGuard=0;window.scrollTo(0,0);render()}",m);pg.wait_for_timeout(400)
 def scroll(y):pg.evaluate('y=>window.scrollTo(0,y)',y);pg.wait_for_timeout(400)
 def folded(v):assert pg.locator('.header149-folded').count()==int(v);assert pg.locator('.smart-tools [data-action=headerAlerts]').is_visible();assert pg.locator('.smart-tools [data-action=headerPrefs]').is_visible();assert pg.locator('.smart-tools [data-action=logout]').is_visible();assert pg.locator('.smart-secondary button').count()==3;assert all(x.is_visible() for x in pg.locator('.smart-secondary button').all())
 mode('AUTO');folded(False);scroll(350);folded(True)
 if os.getenv('RAISA_PREVIEW'):pg.screenshot(path=os.getenv('RAISA_PREVIEW')+'/RAISA_v1.4.9_Compact_Header.png')
 scroll(0);folded(False)
 mode('MANUAL');scroll(350);folded(False);pg.locator('.header149-toggle').click();folded(True);scroll(0);folded(True);pg.locator('.header149-toggle').click();folded(False)
 mode('SEMI');scroll(350);folded(True);scroll(0);folded(True);pg.locator('.header149-toggle').click();folded(False)
 pg.evaluate("page='settings';settingsOpen='appearance';render();window.scrollTo(0,0)");f=pg.locator('#presentationForm');f.locator('[name=headerMode]').select_option('SEMI');f.locator('[name=phoneCountry]').fill('973');f.locator('[name=phoneMin]').fill('8');f.locator('[name=phoneMax]').fill('8')
 if os.getenv('RAISA_PREVIEW'):
  f.locator('[name=phoneCountry]').scroll_into_view_if_needed();pg.screenshot(path=os.getenv('RAISA_PREVIEW')+'/RAISA_v1.4.9_Admin_Settings.png')
 f.locator('button[type=submit]').click();pg.wait_for_function("state.presentation.phoneCountry==='973'&&!busy");assert pg.evaluate("validPhone('36001234')&&!validPhone('3600123')&&!validPhone('360012345')&&validPhone('৩৬০০১২৩৪')");assert pg.evaluate("orderInternational149({phone:'01712345678'})==='8801712345678'&&orderInternational149({phone:'36001234',phoneInternational:'97336001234'})==='97336001234'");assert not errors,errors
 print('PASS: all three header modes, all icons remain visible, admin save, 8-digit validation and historical receipt routing (mock Native)');b.close()
