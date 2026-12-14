"""Real Chromium UI, mock Native bridge; no physical Android clipboard test."""
from pathlib import Path
import ast,re,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
def lum(s):
 v=[int(x)/255 for x in re.findall(r'\d+',s)[:3]];return sum((n/12.92 if n<=.04045 else ((n+.055)/1.055)**2.4)*w for n,w in zip(v,[.2126,.7152,.0722]))
def contrast(a,b):
 x,y=sorted([lum(a),lum(b)]);return (y+.05)/(x+.05)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(ROOT/'app.js').read_text())
 trigger=pg.locator('[data-action=aboutOpen]');trigger.click();d=pg.locator('dialog.about-dialog');assert d.is_visible();assert 'Mehedi Hasan Rakib' in d.inner_text();pg.keyboard.press('Escape');d.wait_for(state="detached")
 pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for()
 for role in ['ADMIN','MANAGER','CASHIER','WAITER','KITCHEN']:
  pg.evaluate('r=>{session.role=r;render()}',role);trigger.click();assert d.is_visible();d.locator('.about-close-icon').click();d.wait_for(state="detached")
 pg.evaluate("session.role='ADMIN';render()")
 check_js='''x=>{let fg=getComputedStyle(x).color,bg;for(let a=x;a;a=a.parentElement){bg=getComputedStyle(a).backgroundColor;if(bg!=='rgba(0, 0, 0, 0)'&&bg!=='transparent')break}return [fg,bg]}'''
 count=0
 for th in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
  for width,font in [(320,100),(390,160),(1024,100)]:
   pg.set_viewport_size({'width':width,'height':844});pg.evaluate('([v,f])=>{theme=v;fontScale=f;render()}',[th,font]);trigger.click();assert d.is_visible();assert d.evaluate('x=>x.scrollWidth<=x.clientWidth+1'),(th,width,font)
   assert d.evaluate('''x=>{let probe=document.createElement('div');probe.style.background='var(--paper)';document.body.append(probe);let ok=getComputedStyle(x).backgroundColor===getComputedStyle(probe).backgroundColor;probe.remove();return ok}''')
   for el in d.locator('h2,h3,small,strong,p:not(:empty),button[data-about-copy=bkash],button.about-close').all():
    pair=el.evaluate(check_js);assert contrast(*pair)>=4.5,(th,width,font,el.inner_text(),pair,contrast(*pair))
   assert '01775017013' in d.inner_text() and '+8801775017013' in d.inner_text();assert '1.3.6' in d.inner_text()
   if th=='emerald' and width==320 and os.getenv('RAISA133_PREVIEW'): d.screenshot(path='/mnt/data/RAISA_1.3.3_About_Preview.png')
   d.locator('.about-close').click();d.wait_for(state="detached");count+=1
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("theme='emerald';lang='en';fontScale=100;render();calls.length=0")
 trigger.click();d.locator('[data-about-copy=contact]').click();pg.wait_for_function("document.querySelector('.about-copy-status').textContent==='Number copied.'");d.locator('[data-about-copy=bkash]').click();pg.wait_for_function("calls.some(c=>c.action==='copyProjectNumber'&&c.kind==='bkash')");assert pg.evaluate("calls.filter(c=>c.action==='copyProjectNumber').map(c=>c.kind)")==['contact','bkash'];assert pg.evaluate("calls.every(c=>c.action==='copyProjectNumber')")
 pg.evaluate("window.closeOpenDialog()");d.wait_for(state="detached")
 pg.evaluate("lang='bn';render()");trigger.click();assert 'অনুদান সম্পূর্ণ ঐচ্ছিক' in d.inner_text();assert d.evaluate('x=>x.scrollWidth<=x.clientWidth+1');pg.evaluate("window.closeOpenDialog()");d.wait_for(state="detached")
 # Failed native copy must not advertise success.
 pg.evaluate('''window.Native.call=(id,raw)=>{setTimeout(()=>receive(id,JSON.stringify({ok:false,error:'copy rejected'})),0)}''');pg.evaluate("lang='en';render()");trigger.click();d.locator('[data-about-copy=contact]').click();pg.wait_for_function("document.querySelector('.about-copy-status').classList.contains('copy-error')");assert 'Could not copy' in d.inner_text();d.locator('.about-close-icon').click()
 assert not errors,errors;b.close()
print(f'PASS: {count} About theme/viewport/font combinations, 5 signed-in roles + signed-out, English/Bangla, both local copy requests, copy rejection, Escape and Android-back handler (mock Native bridge).')
