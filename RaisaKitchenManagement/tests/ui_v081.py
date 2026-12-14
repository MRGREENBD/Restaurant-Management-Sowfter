"""Mock Android bridge tests for pairing, diagnostics, and sign-in recovery."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
MOCK='''window.calls=[];window.failLogin=true;window.failState=false;window.Native={call(id,raw){let q=JSON.parse(raw);calls.push(q);let r={ok:true};switch(q.action){case 'device':r={ok:true,mode:'CLIENT',host:'192.168.1.10',lang:'en'};break;case 'connectionTest':r={ok:false,code:'PIN_MISMATCH',error:'Server fingerprint changed; scan fresh QR'};break;case 'pairingText':r={ok:true,host:'192.168.1.10',pin:'b'.repeat(64)};break;case 'login':r=failLogin?{ok:false,error:'Invalid username or password'}:{ok:true,role:'WAITER',name:'Test',user:'u'};break;case 'loadDraft':r={ok:true,data:{}};break;case 'pending':r={ok:true,pending:[]};break;case 'state':r=failState?{ok:false,error:'STATE_SERVER_FAILED'}:{ok:true,online:true,items:[],categories:[],tables:[],orders:[],users:[],jobs:[],printers:[]};break;}setTimeout(()=>window.receive(id,JSON.stringify(r)),0)}}'''
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844});page.set_default_timeout(5000);errs=[];page.on('pageerror',lambda x:errs.append(str(x)))
 page.set_content('<div id="app"></div><div id="toast"></div>');page.evaluate(MOCK);page.evaluate((ROOT/'app.js').read_text());page.locator('#login').wait_for()
 page.locator('[data-action=connectionTest]').click();page.wait_for_function('document.querySelector("#loginNotice").textContent.includes("fingerprint changed")')
 page.locator('[data-action=repairHost]').click();page.locator('#clientSetup').wait_for();page.evaluate('window.pairingResult(JSON.stringify({ok:true,host:"192.168.1.10",pin:"b".repeat(64)}))');assert page.locator('#clientSetup [name=pin]').input_value()=='b'*64
 page.locator('#clientSetup button:not([type])').click();page.wait_for_function('calls.some(q=>q.action==="repairHost" && q.pin==="b".repeat(64))');page.wait_for_function('document.querySelector("#loginNotice").textContent.includes("verified")')
 def sign():
  page.locator('#login [name=username]').fill('waiter');page.locator('#login [name=password]').fill('abc');page.locator('#login button').click()
 sign();page.wait_for_function('document.querySelector("#loginNotice").textContent.includes("Invalid username")');page.evaluate('failLogin=false;failState=true');sign();page.wait_for_function('document.querySelector("#loginNotice").textContent.includes("initial data could not load")');assert page.evaluate('calls.some(q=>q.action==="logout")');page.evaluate('failState=false');sign();page.locator('nav').wait_for();assert not errs,errs;b.close()
print('PASS: persistent login error, connection test, repair QR workflow, recovery from initial state failure and waiter sign-in (mock bridge)')
