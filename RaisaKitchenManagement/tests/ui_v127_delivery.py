from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'").replace("case 'vat':","case 'deliveryChargeSettings':db.deliveryChargeSettings=q;break;case 'vat':").replace('total:subtotal+vat','deliveryCharge:q.expectedDeliveryCharge||0,total:subtotal+vat+(q.expectedDeliveryCharge||0)')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)));pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for()
 pg.evaluate("page='settings';settingsOpen='dining';show()")
 f=pg.locator('#deliveryChargeSettingsForm');f.locator('[name=enabled]').check();f.locator('[name=fixed]').fill('60');f.locator('[name=allowWaiver]').check();f.locator('[type=submit]').click();pg.wait_for_function('state.deliveryChargeSettings?.enabled===true');pg.wait_for_function('!busy');assert pg.evaluate('state.deliveryChargeSettings.fixed')==6000
 pg.evaluate("draft=fresh();draft.type='DELIVERY';draft.phone='01712345678';draft.address='Dhaka';draft.customerReady=true;draft.items=[{line:'l1',item:'I1',name:'Chicken Grill',portion:'half',qty:2,price:15000,note:''}];page='new';show()")
 assert pg.locator('#basketTotal').inner_text()=='৳360.00';assert pg.locator('#basketDeliveryFee').inner_text()=='৳60.00'
 pg.locator('[data-delivery-waive]').check();assert pg.locator('#basketTotal').inner_text()=='৳300.00';pg.locator('[data-delivery-waive]').uncheck();assert pg.locator('#basketTotal').inner_text()=='৳360.00'
 pg.evaluate("state.deliveryChargeSettings.freeEnabled=true;state.deliveryChargeSettings.threshold=30000;show()");assert pg.locator('#basketTotal').inner_text()=='৳300.00';pg.locator('[data-action=minus]').click();assert pg.locator('#basketTotal').inner_text()=='৳210.00'
 pg.evaluate("state.deliveryChargeSettings.freeEnabled=false;state.deliveryChargeSettings.mode='MANUAL';show()");pg.locator('#deliveryManual').fill('72.50');assert pg.locator('#basketTotal').inner_text()=='৳222.50';pg.locator('#deliveryManual').fill('bad');assert pg.evaluate("(()=>{try{prepareDeliveryFee();return false}catch(e){return true}})()");pg.locator('#deliveryManual').fill('72.50');pg.evaluate('prepareDeliveryFee()');assert pg.evaluate('draft.expectedDeliveryCharge')==7250
 pg.evaluate("draft.revision=1;draft.deliveryCharge=6000;state.deliveryChargeSettings.enabled=false;show()");assert pg.locator('#basketTotal').inner_text()=='৳210.00';pg.evaluate("draft.revision=0;draft.deliveryCharge=0;show()");assert pg.locator('.delivery-fee-editor').count()==0
 pg.evaluate("state.deliveryChargeSettings.enabled=true;state.deliveryChargeSettings.mode='FIXED';draft.type='PICKUP';show()");assert pg.locator('.delivery-fee-editor').count()==0 and pg.locator('#basketTotal').inner_text()=='৳150.00';pg.evaluate("draft.type='DELIVERY';draft.customerReady=true;show()")
 # Layout checks for ten themes and two font scales on mobile.
 count=0
 for theme in pg.evaluate('palettes.map(x=>x[0])'):
  for font in ['100','160']:
   pg.evaluate('([t,f])=>{document.documentElement.dataset.theme=t;document.documentElement.dataset.font=f;show()}',[theme,font]);assert pg.locator('.delivery-fee-editor').evaluate('x=>x.scrollWidth<=x.clientWidth+1'),(theme,font);count+=1
 pg.evaluate("document.documentElement.dataset.theme='emerald';document.documentElement.dataset.font='100';show()")
 pg.locator('.delivery-fee-editor').screenshot(path='/mnt/data/Raisa_v1.2.7_Delivery_Charge_Preview.png');pg.locator('[data-action=submit]').click();pg.wait_for_function('calls.some(x=>x.action==="order")');q=pg.evaluate('calls.filter(x=>x.action==="order").at(-1)');assert q['expectedDeliveryCharge']==6000,q;pg.wait_for_function('!busy');assert not errors,errors;b.close()
 print(f'PASS: {count} delivery fee layouts, admin save, fixed/waive/free threshold, manual validation, saved fee, pickup isolation, and order fee payload (Chromium mock bridge).')
