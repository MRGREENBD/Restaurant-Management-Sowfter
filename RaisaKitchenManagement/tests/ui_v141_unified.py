"""Chromium layout tests using mock Native; not Android integration."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST',initialized:true,ip:'192.168.1.10'","mode:'CLIENT',initialized:true,host:'192.168.1.10',lang:'en',theme:'emerald',unifiedLayout:'D',ip:'192.168.1.10'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
mock=mock.replace("case 'state':", "case 'presentationSettings':db.presentation={...q};break;case 'connectionTest':r.message='Connection OK';break;case 'discover':r.servers=[];break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(4000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0')
 pg.evaluate("""db.presentation={paymentLayout:'C',confirmationDesign:'B',historyLayout:'B',unifiedLayout:'D'};db.orders=[{id:'o',queue:'035',type:'DINE_IN',table:'T1',tableName:'Table 1',owner:'u',waiter:'Admin',revision:1,status:'ACTIVE',kitchen:'READY',currency:'BDT',subtotal:155000,total:155000,paid:0,created:Date.now(),receiptState:'NOT_PRINTED',items:[{line:'l',item:'I1',name:'Chicken Grill',qty:1,price:155000,portion:'full'}]}];db.serviceControls={layout:'C',actions:{}};""")
 pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#login').wait_for();pg.wait_for_function('!busy')
 assert pg.locator('.login-tool-grid').first.locator('button').count()==4
 assert pg.locator('.login-footer button').count()==3
 pg.locator('[data-action=connectionTest]').click();pg.wait_for_function("document.querySelector('#loginNotice').textContent==='Connection OK'")
 pg.locator('[data-action=aboutOpen]').click();pg.locator('.about-dialog').wait_for();assert '1.4.1' in pg.locator('.about-dialog').inner_text();pg.keyboard.press('Escape')
 pg.locator('[data-action=themeOpen]').click();pg.locator('[data-action=theme][data-id=royal]').click();pg.wait_for_function("theme==='royal'&&!busy");pg.locator('[data-action=themeClose]').click();pg.locator('[data-action=lang]').click();pg.wait_for_function("lang==='bn'&&!busy");pg.locator('[data-action=lang]').click();pg.wait_for_function("lang==='en'&&!busy")
 pg.locator('[data-action=repairHost]').click();pg.wait_for_function("calls.some(c=>c.action==='discover')&&!busy");assert pg.locator('#clientForm #discovered').count()==1
 pg.locator('[data-action=changeHost]').click();pg.locator('#customDialogInput').wait_for();pg.locator('[data-custom-cancel]').click();pg.wait_for_function('!busy')
 pg.locator('.login-more summary').click();assert pg.locator('[data-action=diagnosticsExport]').is_visible();pg.locator('[data-action=displayEnter]').click();pg.locator('#displayPin').wait_for();pg.evaluate('render()')
 themes=['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite'];lc=oc=0
 def geom(sel):
  return pg.locator(sel).first.evaluate('''el=>{let b=el.getBoundingClientRect();return b.width>0&&el.scrollWidth<=el.clientWidth+2&&b.right<=innerWidth+2&&b.left>=-2}''')
 for width,font in [(320,160),(390,100),(1024,100)]:
  pg.set_viewport_size({'width':width,'height':844})
  result=pg.evaluate("""([themes,font])=>{let count=0;for(let th of themes)for(let layout of 'ABCD'){theme=th;fontScale=font;device.unifiedLayout=layout;render();for(let sel of ['.login-unified','.login-tool-grid']){let el=document.querySelector(sel),b=el.getBoundingClientRect();if(!(b.width>0&&el.scrollWidth<=el.clientWidth+2&&b.right<=innerWidth+2&&b.left>=-2))throw Error([th,layout,sel,innerWidth]);}let bs=[...document.querySelectorAll('.login-footer button')].map(x=>x.getBoundingClientRect());if(!bs.every(x=>x.height===bs[0].height&&x.top===bs[0].top))throw Error('footer alignment');count++}return count}""",[themes,font]);lc+=result
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("lang='en';theme='emerald';fontScale=100;device.unifiedLayout='D';render()")
 pg.screenshot(path='/mnt/data/RAISA_141_Client_Login.png',full_page=True)
 pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.wait_for_function('!busy');pg.evaluate("page='detail';selectedOrder='o';show()")
 assert pg.locator('.order-action-grid [data-action=serviceTransfer]').count()==1
 assert pg.locator('.order-action-grid [data-action=tableTransfer]').count()==1
 assert pg.locator('.order-action-grid [data-action=closeOrder]').count()==1
 assert pg.locator('.order-payment').count()==1
 for width,font in [(320,160),(390,100),(1024,100)]:
  pg.set_viewport_size({'width':width,'height':844})
  result=pg.evaluate("""([themes,font])=>{let count=0;for(let th of themes)for(let layout of 'ABCD'){theme=th;fontScale=font;state.presentation.unifiedLayout=layout;render();let el=document.querySelector('.order-action-grid'),b=el.getBoundingClientRect();if(!(b.width>0&&el.scrollWidth<=el.clientWidth+2&&b.right<=innerWidth+2&&b.left>=-2))throw Error([th,layout,innerWidth]);if(![...el.querySelectorAll('button')].every(x=>x.getBoundingClientRect().width>=44&&x.getBoundingClientRect().height>=44))throw Error('touch target');count++}return count}""",[themes,font]);oc+=result
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("theme='emerald';fontScale=100;state.presentation.unifiedLayout='D';render()")
 pg.locator('.order-action-grid').screenshot(path='/mnt/data/RAISA_141_Order_Actions.png')
 pg.evaluate("page='settings';settingsOpen='appearance';show()")
 f=pg.locator('#presentationForm');assert f.is_visible();f.locator('[name=unifiedLayout]').select_option('C');assert pg.locator('#unifiedPreview').get_attribute('data-layout')=='C';f.locator('button[type=submit]').click();pg.wait_for_function("state.presentation.unifiedLayout==='C'&&!busy");assert pg.evaluate("calls.some(x=>x.action==='presentationSettings'&&x.unifiedLayout==='C')")
 pg.evaluate("page='detail';selectedOrder='o';show()")
 assert pg.locator('.order-action-grid [data-action=edit]').get_attribute('title')=='Edit';assert pg.locator('.order-action-grid [data-action=closeOrder] .button-label').evaluate('el=>el.getBoundingClientRect().width>5')
 pg.locator('.order-action-grid [data-action=edit]').dispatch_event('pointerdown');assert pg.locator('#unifiedHint').inner_text()=='Edit'
 pg.evaluate("session.role='WAITER';page='settings';render()")
 assert pg.locator('#presentationForm').count()==0
 assert not errors,errors;b.close();print(f'PASS: {lc} login and {oc} order action layout/theme/viewport cases; connection controls, local language/theme/about, tooltip, Admin design save/preview, waiter restriction (mock bridge)')
