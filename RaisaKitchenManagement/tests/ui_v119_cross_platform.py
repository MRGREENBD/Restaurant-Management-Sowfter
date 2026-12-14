from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'").replace("case 'loadDraft':","case 'navigationSettings':db.navigation={...q};break;case 'loadDraft':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':360,'height':780});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)));pg.on('dialog',lambda d:d.accept());pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate("db.paymentSettings={CASH:true,BKASH:true,CARD:true};db.orders=[{id:'o',queue:'001',status:'ACTIVE',type:'PICKUP',owner:'u',currency:'BDT',total:85000,paid:0,created:Date.now(),revision:1,kitchen:'READY',items:[]}];");pg.evaluate((root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.locator('[data-action=moreMenu]').click();pg.locator('#moreDialog [data-id=orders]').click()
 for m in ['BKASH','CARD']:
  pg.locator(f'[data-action=paymentMethod][data-id="o|{m}"]').click();assert pg.locator('.cash-presets').is_hidden();assert pg.locator('[data-tender=o]').is_hidden();assert pg.locator('[data-pay-ref=o]').is_visible()==(m=='BKASH');assert '850' in pg.locator('[data-change=o]').inner_text()
 pg.locator('[data-action=paymentMethod][data-id="o|CASH"]').click();assert pg.locator('.cash-presets').is_visible();pg.locator('[data-action=cashPreset][data-id="o|1000"]').click();assert pg.locator('[data-tender=o]').input_value()=='1000'
 pg.locator('[data-action=equalSplit][data-id=o]').click();pg.locator('[data-fin-method=BKASH]').click();assert pg.locator('#financeAmount').input_value()=='';assert pg.locator('[data-fin-confirm]').is_disabled();pg.locator('[data-fin-people="3"]').click();assert pg.locator('#financeAmount').input_value()=='';pg.locator('#financeAmount').fill('200');assert pg.locator('[data-fin-confirm]').is_enabled();pg.locator('[data-fin-method=CARD]').click();assert pg.locator('#financeAmount').input_value()=='';pg.locator('#financeDialog [data-action=quickClose]').click()
 assert pg.locator('nav [data-id=settings]').count()==0;pg.locator('[data-action=moreMenu]').click();pg.locator('#moreDialog [data-id=settings]').click();pg.locator('#navigationForm').wait_for(state='attached');g=pg.locator('[data-settings-key=navigation]');g.locator('summary').first.click();f=pg.locator('#navigationForm');f.locator('.home-role').first.locator('summary').click();f.locator('[name=home_ADMIN][value=dining]').uncheck();f.locator('[name=home_ADMIN][value=settings]').check();f.locator('button[type=submit]').click();pg.wait_for_function("db.navigation?.home?.ADMIN?.includes('settings')");pg.wait_for_timeout(250);assert pg.locator('nav [data-id=dining]').count()==0;assert pg.locator('nav [data-id=settings]').count()==1
 pg.locator('[data-action=navCollapse]').click();assert pg.locator('nav').is_hidden();pg.locator('[data-action=moreMenu]').click();assert pg.locator('#moreDialog [data-id=dining]').is_visible();pg.locator('#moreDialog [data-action=quickClose]').click();pg.locator('[data-action=navCollapse]').click();assert pg.locator('nav').is_visible()
 pg.evaluate("document.documentElement.dataset.font='160';document.documentElement.dataset.theme='emerald'");pg.locator('[data-action=moreMenu]').click();assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1');
 def contrast(a,b):
  def lum(s):
   import re
   v=[int(x)/255 for x in re.findall(r'\d+',s)[:3]];v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v];return .2126*v[0]+.7152*v[1]+.0722*v[2]
  x,y=sorted([lum(a),lum(b)]);return (y+.05)/(x+.05)
 for theme in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
  pg.evaluate('(v)=>document.documentElement.dataset.theme=v',theme);d=pg.locator('#moreDialog');fg,bg=d.evaluate('(x)=>[getComputedStyle(x).color,getComputedStyle(x).backgroundColor]');assert contrast(fg,bg)>=4.5,(theme,fg,bg)
 assert pg.evaluate("(()=>{let ev=new WheelEvent('wheel',{ctrlKey:true,cancelable:true});document.dispatchEvent(ev);return ev.defaultPrevented})()")
 assert not errors,errors;b.close()
print('PASS: hidden noncash amount and bKash-only reference, cash-only presets, split method change, role navigation save, More access, collapse, 360px/160%, dialog text contrast in all ten themes, Ctrl-wheel prevention (mock bridge).')
