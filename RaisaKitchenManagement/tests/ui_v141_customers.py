"""Browser regression, mock native bridge; no Android transport or SQLite."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
mock=mock.replace("case 'state':", """case 'customerLookup':r={ok:true,found:q.phone==='01712345678',suggestions:q.phone==='01712345678'?[{name:'Rahim',address:'House 12',coordinates:'23.1, 90.2'},{name:'Rahim',address:'Office 7',coordinates:'23.2, 90.3'}]:[]};break;case 'state':""")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(3000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#login').wait_for();pg.locator('#username').fill('admin');pg.locator('#password').fill('abc');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.wait_for_function('!busy')
 for typ in ['DELIVERY','PICKUP']:
  pg.evaluate("kind=>{draft={type:kind,phone:'',name:'',address:'',road:'',coordinates:'',items:[],id:'d'+kind,revision:0};page='new';show()}",typ)
  pg.locator('#customerPhone').fill('০১৭১২৩৪৫৬৭৮');pg.locator('.saved-address-choice').nth(1).wait_for();assert pg.locator('#customerAddress').input_value()=='';assert pg.locator('.saved-address-choice').count()==2
  pg.locator('.saved-address-choice').nth(1).click();assert pg.locator('#customerAddress').input_value()=='Office 7';assert pg.locator('[data-draft=coordinates]').input_value()=='23.2, 90.3';assert pg.locator('#customerName').input_value()=='Rahim'
  pg.locator('#customerAddress').fill('Manual address');assert pg.locator('#customerAddress').input_value()=='Manual address'
  pg.locator('#customerPhone').fill('01812345678');assert pg.locator('#customerAddress').input_value()=='';assert pg.locator('[data-draft=coordinates]').input_value()=='';assert pg.locator('.saved-address-choice').count()==0
  pg.wait_for_function("document.querySelector('#customerLookupStatus').textContent.includes('New customer')||document.querySelector('#customerLookupStatus').textContent.includes('নতুন গ্রাহক')");assert pg.locator('.saved-address-choice').count()==0
  pg.locator('#customerPhone').fill('01712345678');pg.locator('.saved-address-choice').first.wait_for();pg.locator('.saved-address-choice').first.click();pg.locator('[data-action=customerContinue]').click();assert pg.locator('#searchFood').is_visible()
  print('PASS:',typ,'exact match, multiple choices, Bengali digits, manual address, phone change clears old GPS, new number, continue',flush=True)
 assert not errors,errors;b.close()
