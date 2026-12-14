from pathlib import Path
import ast, os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("case 'state':", "case 'driverReport':r={ok:true,rows:[],requests:window.req171||[],dispatch:{riders:[],orders:[]}};break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0; Native.notificationsAllowed=()=>true; Native.alerts165Available=()=>true');pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');pg.evaluate("lang='en';theme='light';page='dining';db.presentation={headerStyle:'MINIMAL'};state.presentation=db.presentation;render()")
 pg.locator('[data-action=headerAlerts]').click();assert pg.locator('.request-empty171').is_visible()
 pg.evaluate('''window.req171=[{id:'r1',order:'o1',queue:'017',driverName:'del',kind:'ADDRESS',address:'New address',status:'PENDING'}];window.bill171={id:'o1',queue:'018',type:'DINE_IN',status:'ACTIVE',billRequested:true,billEventId:'be1',tableName:'Table 5',total:58000,items:[],created:Date.now(),currency:'BDT'};''')
 def update(bill,rider):
  pg.evaluate('''async ([b,r])=>{db.orders=b?[{...bill171}]:[];db.driverRequestCount=r;await refresh(false)}''',[bill,rider])
 def check(bill,rider):
  assert pg.locator('[data-request171=bill]').count()==int(bool(bill));assert pg.locator('[data-request171=rider]').count()==int(bool(rider));assert pg.locator('.smart-alert-count').inner_text()==(str(bill+rider) if bill+rider else '0')
  assert pg.locator('.smart-alert-count').is_visible()==bool(bill+rider)
 for bill,rider in [(0,0),(1,0),(0,2),(1,2),(0,0)]:update(bill,rider);check(bill,rider)
 update(1,1);check(1,1)
 pg.locator('[data-request171=rider]').click();pg.wait_for_function("page==='driverOps'&&driverControlTab==='requests'&&!busy&&driverReport?.requests?.length===1");assert pg.get_by_text('New address',exact=False).is_visible();assert not pg.locator('#smartHeaderPanel').is_visible();assert pg.evaluate("calls.some(x=>x.action==='driverReport')")
 pg.locator('[data-action=headerAlerts]').click();pg.locator('[data-request171=bill]').click();pg.wait_for_function("page==='billRequests'&&!busy");assert pg.get_by_text('Table 5 · #018').is_visible();assert not pg.locator('#smartHeaderPanel').is_visible()
 pg.locator('[data-action=headerAlerts]').click();pg.evaluate('''async()=>{db.orders[0].billAcknowledgedAt=Date.now();await refresh(false)}''');check(0,1);assert pg.evaluate('billRows().length')==1
 pg.evaluate('''async()=>{db.driverRequestCount=0;await refresh(false)}''');check(0,0)
 # Test both header styles, each locale/theme, and large font at narrow widths.
 count=0
 for style in ['MINIMAL','CLASSIC']:
  for lng in ['en','bn']:
   for theme in ['light','emerald']:
    for width in [320,360,390,768,1280]:
     pg.set_viewport_size({'width':width,'height':844});pg.evaluate('''([h,l,t])=>{state.presentation.headerStyle=h;db.presentation.headerStyle=h;lang=l;theme=t; fontScale=160;state.orders=[{...bill171}];state.driverRequestCount=2;page='dining';headerPanel='alerts';render()}''',[style,lng,theme]);check(1,2)
     assert pg.locator('.request-list171').evaluate('el=>el.scrollWidth<=el.clientWidth+2'),(style,lng,theme,width)
     assert pg.evaluate('document.documentElement.scrollWidth<=document.documentElement.clientWidth+3'),(style,lng,theme,width)
     count+=1
 # Permission checks: no request counts or entry for roles without access.
 pg.evaluate("session.role='WAITER';delete session.permissions;state.presentation.headerStyle='MINIMAL';page='dining';headerPanel='alerts';render()")
 assert pg.evaluate("!actionAllowed('openRiderRequests171')&&!actionAllowed('openBillRequests')");check(0,0)
 # Restore admin, show stale cache warning and ensure no native alert fallback on refresh.
 pg.evaluate("session.role='ADMIN';delete session.permissions;lang='en';theme='light';fontScale=100;state.online=false;page='dining';headerPanel='alerts';render()")
 assert pg.get_by_text('Server disconnected — showing saved data').is_visible();assert pg.evaluate('nativeAlertOwner169()')
 pg.evaluate("state.online=true;headerPanel='alerts';render()");pg.set_viewport_size({'width':390,'height':844});pg.locator('#smartHeaderPanel').screenshot(path=os.environ.get('RAISA_171_PREVIEW','/mnt/data/work171/requests171.png'))
 assert not errors,errors;b.close()
 print(f'PASS: five request-count combinations, direct Rider Requests and Bill Requests navigation, acknowledged bills remain in inbox, counts update without page navigation, {count} responsive header checks, role restrictions, offline warning, native notification owner retained (Chromium/mock bridge).')
