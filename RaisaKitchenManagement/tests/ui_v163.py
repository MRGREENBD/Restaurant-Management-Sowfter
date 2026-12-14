from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text()); mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("case 'state':r={ok:true,online:true,...db};break;", "case 'workflow163':db.workflow163=q.profiles;break;case 'state':r={ok:true,online:true,...db};break;")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<meta name="viewport" content="width=device-width, initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');pg.evaluate("lang='en';theme='emerald';page='settings';settingsOpen='dining';show()")
 f=pg.locator('#workflow163Form');assert f.count()==1;assert f.locator('details').count()==3
 f.locator('[name=DINE_IN_bypass]').uncheck();f.locator('details').nth(1).locator('summary').click();f.locator('[name=PICKUP_requirePay]').uncheck();f.locator('details').nth(2).locator('summary').click();f.locator('[name=DELIVERY_direct]').uncheck();f.locator('[name=DELIVERY_requireRider]').check();f.locator('[data-action=workflowSave163]').click();pg.wait_for_function('!busy&&calls.some(c=>c.action==="workflow163")')
 assert pg.evaluate("db.workflow163.DINE_IN.bypass===false&&db.workflow163.PICKUP.requirePay===false&&db.workflow163.DELIVERY.direct===false&&db.workflow163.DELIVERY.requireRider===true")
 for w in [320,390,768,1280]:
  pg.set_viewport_size({'width':w,'height':844});pg.evaluate("page='settings';settingsOpen='dining';show();document.querySelectorAll('.workflow163-card').forEach(x=>x.open=true)");assert f.evaluate('el=>el.scrollWidth<=el.clientWidth+1'),w
 pg.set_viewport_size({'width':390,'height':844});pg.locator('#workflow163Form').screenshot(path='/mnt/data/RAISA_163_Workflow.png')
 pg.evaluate("""session.role='DRIVER';delete session.permissions;page='driver';state.online=true;state.orders=[{id:'o',type:'DELIVERY',queue:'035',assignment:'epoch',revision:3,kotRevision:2,created:Date.now()-300000,kitchen:'QUEUED',status:'ACTIVE',fulfillment:'PENDING',name:'Test',phone:'01712345678',address:'Test',currency:'BDT',total:58000,paid:0,due:58000,items:[]}];state.workflow163.DELIVERY.bypass=true;state.workflow163.DELIVERY.direct=false;show()""")
 assert pg.locator('[data-action=driverPickup163]').count()==1;assert pg.locator('[data-action=driverComplete]').count()==0
 pg.evaluate("state.orders[0].fulfillment='OUT_FOR_DELIVERY';show()")
 assert pg.locator('[data-action=driverPickup163]').count()==0;assert pg.locator('[data-action=driverComplete]').count()==1
 pg.evaluate("state.workflow163.DELIVERY.bypass=false;show()")
 assert pg.locator('[data-action=driverComplete]').count()==0
 pg.evaluate("state.workflow163.DELIVERY.bypass=true;state.workflow163.DELIVERY.direct=true;state.orders[0].fulfillment='PENDING';show()")
 assert pg.locator('[data-action=driverComplete]').count()==1
 pg.locator('.driver-order').screenshot(path='/mnt/data/RAISA_163_Rider.png')
 pg.evaluate("state.workflow163.DELIVERY.requirePay=true;show()")
 assert pg.locator('[data-action=driverComplete]').count()==0
 assert not errors,errors;b.close()
print('PASS: three independent workflow settings saved, 4 responsive widths, driver ready bypass, direct vs picked-up flow, full-payment gate (Chromium mock bridge)')
