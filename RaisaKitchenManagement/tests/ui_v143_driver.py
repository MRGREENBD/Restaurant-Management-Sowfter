"""Chromium test using real app.js and a simulated Native bridge, not Android/server integration."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'CLIENT',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'DRIVER',name:'driver',user:'u'")
mock=mock.replace("case 'state':r={ok:true,online:true,...db};break;case 'pending':r={ok:true,pending:[]};break;", "case 'state':r={ok:true,online:window.isOnline,...db};break;case 'pending':r={ok:true,pending:window.queue};break;case 'driverCancel':case 'driverRequest':case 'driverComplete':window.queue.push({id:q.op,data:{...q,type:'DELIVERY'},state:'PENDING'});r.queued=true;break;case 'driverReport':r={ok:true,dispatch:{settings:{enabled:true,capacity:3,readyOnly:true,individual:{}},riders:[{id:'riderA',name:'Rider A',online:true,capacity:3},{id:'riderB',name:'Rider B',online:true,capacity:3}],orders:[{id:'o2',queue:'036',name:'Test customer',driver:'',kitchen:'READY',revision:1}]},rows:[{id:'o',queue:'035',driver:'riderA',driverName:'Rider A',day:'2026-12-12',currency:'BDT',total:155000,cod:155000,collected:140000,settled:0,cashDue:140000,shortDue:15000,actualDue:155000,adjustment:0,revision:3,completedAt:Date.now()}],requests:[{id:'r1',order:'o',queue:'035',driverName:'Driver',kind:'CANCEL',reason:'Customer did not pay',total:155000,paid:0,currency:'BDT'}]};break;")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.evaluate("""window.isOnline=true;window.queue=[];db.orders=[{id:'o',type:'DELIVERY',queue:'035',assignment:'epoch',revision:3,kotRevision:2,created:Date.now()-300000,kitchen:'READY',status:'ACTIVE',name:'Sample customer',phone:'01712345678',address:'Sample address',coordinates:'26.223500, 50.587600',currency:'BDT',total:155000,subtotal:147000,deliveryCharge:8000,paid:0,due:155000,items:[{name:'Mandi Chicken',portion:'Half',qty:2,price:73500}]}];db.driverRequests=[];db.driverCount=8;db.serverTime=Date.now();""")
 pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('.driver-order').wait_for();pg.wait_for_function('!busy')
 assert pg.evaluate("allTabs().length===1&&allTabs()[0][0]==='driver'&&!pageAllowed('reports')&&!actionAllowed('pay','o')")
 pg.locator('[data-action=headerPrefs]').click();assert pg.locator('[data-action=themeOpen]').count()>=1 and pg.locator('.driver-details').count()==0 and '1,550' not in pg.locator('.driver-order').inner_text() # currency formatter uses fixed decimal, not grouping
 assert '1550.00' in pg.locator('.driver-order').inner_text()
 pg.locator('[data-action=themeOpen]').first.click();pg.locator('[data-action=theme][data-id=royal]').click();pg.wait_for_function("theme==='royal'&&!busy");pg.locator('[data-action=themeClose]').click();pg.locator('[data-action=driverExpand]').click();assert 'Mandi Chicken' in pg.locator('.driver-details').inner_text()
 pg.evaluate('show()');assert pg.locator('.driver-details').count()==1
 count=0
 for th in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
  for width,font in [(320,160),(390,100),(1024,100)]:
   pg.set_viewport_size({'width':width,'height':844});pg.evaluate('([v,f])=>{theme=v;document.documentElement.dataset.theme=v;document.documentElement.dataset.font=f;show()}',[th,str(font)])
   assert pg.locator('.driver-order').evaluate('el=>el.scrollWidth<=el.clientWidth+1'),(th,width,font)
   count+=1
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("theme='emerald';document.documentElement.dataset.theme='emerald';document.documentElement.dataset.font='100';isOnline=false;state.online=false;show()")
 pg.locator('[data-action=driverCancel]').click();pg.locator('#customDialogInput').fill('Customer did not pay');pg.locator('[data-custom-confirm]').click();pg.locator('[data-custom-confirm]').click();pg.wait_for_function("queue.some(x=>x.data.action==='driverCancel')&&!busy")
 assert pg.locator('[data-action=driverComplete]').count()==0 and pg.locator('[data-action=driverCancel]').count()==0
 assert pg.evaluate("queue[0].data.revision===3&&queue[0].data.assignment==='epoch'&&queue[0].data.reason==='Customer did not pay'")
 pg.evaluate("queue=[];db.driverRequests=[{id:'r',order:'o',kind:'CANCEL',status:'PENDING',queue:'035'}];pending=[];state.driverRequests=db.driverRequests;state.online=true;isOnline=true;show()")
 assert pg.locator('[data-action=driverComplete]').count()==0
 pg.evaluate("db.driverRequests=[];state.driverRequests=[];state.online=false;isOnline=false;show()")
 pg.locator('[data-driver-received]').fill('1400');pg.locator('[data-action=driverComplete]').click();pg.locator('[data-custom-confirm]').click();pg.locator('[data-custom-confirm]').click();pg.wait_for_function("queue.some(x=>x.data.action==='driverComplete')&&!busy")
 assert pg.evaluate("queue[0].data.revision===3&&queue[0].data.kotRevision===2&&queue[0].data.completedAt>0&&queue[0].data.collected===140000")
 assert pg.locator('[data-action=driverComplete]').count()==0
 pg.evaluate("session.role='CASHIER';delete session.permissions;state.online=true;page='driverOps';show()")
 pg.evaluate('loadDriverReport()');assert pg.locator('.dispatch-board').count()==1;assert pg.locator('[data-dispatch-order]').count()==1
 pg.locator('[data-driver-control=requests]').click();assert 'Customer did not pay' in pg.locator('#main').inner_text();assert pg.locator('[data-action=driverReview]').count()==2;assert pg.locator('[data-action=driverAdjust]').count()==1
 pg.locator('[data-driver-control=settlement]').click();assert pg.locator('[data-action=driverSettle]').count()==1
 assert not errs,errs;b.close()
 print(f'PASS: driver-only navigation, expandable items/amount, {count} responsive theme layouts, offline cancellation and short-payment completion payloads, personal theme, dispatch board, settlement & cashier inbox (mock bridge)')
