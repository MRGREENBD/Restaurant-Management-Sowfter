from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("case 'loadDraft':", """case 'printCancelAll160': {let n=db.jobs.filter(j=>['PENDING','FAILED','NEEDS_REVIEW'].includes(j.state)).length;db.jobs=db.jobs.filter(j=>j.state==='SENDING');db.printCounts={total:db.jobs.length,SENDING:db.jobs.length};r={ok:true,cancelled:n,sending:db.jobs.length};break;}case 'printHistory':r={ok:true,history:[],counts:{},historyPage:0,historyCount:0};break;case 'backup159Precheck160':r={ok:true,integrity:true,orders:0,pending:0,blocking:db.jobs.filter(j=>['PENDING','SENDING'].includes(j.state)).length};break;case 'loadDraft':""")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(4000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<meta name="viewport" content="width=device-width, initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy')
 pg.evaluate("theme='emerald';lang='en';db.jobs=['NEEDS_REVIEW','PENDING','SENDING'].map((state,i)=>({id:'j'+i,queue:'02'+(4+i),role:'KITCHEN',title:'NEW ORDER',state,created:Date.now(),attempts:0,printer:'Unconfigured',actor:'admin',error:'Restored backup; verify paper before retry'}));db.printCounts={total:3,PENDING:1,NEEDS_REVIEW:1,SENDING:1};state={...state,...db};page='printHistory';show()")
 for width in [320,360,390,600,1280]:
  pg.set_viewport_size({'width':width,'height':844})
  for lang in ['en','bn']:
   for font in [100,140]:
    pg.evaluate('([l,f])=>{lang=l;fontScale=f;show();toast("Notification test", "warning")}',[lang,font]);pg.wait_for_timeout(220)
    assert pg.evaluate('''()=>{let t=document.querySelector('#toast').getBoundingClientRect(),g=document.querySelector('#printQueueJobs .pq160-actions'),r=g.getBoundingClientRect(),a=[...g.children].map(x=>x.getBoundingClientRect());return t.top>=0&&t.top<30&&t.right<=innerWidth&&a.length===2&&a.every(x=>x.left>=r.left-1&&x.right<=r.right+1)&&Math.abs(a[0].height-a[1].height)<2}'''),(width,lang,font)
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("lang='en';fontScale=100;show();toast('Ready','success')");pg.locator('#toast .toast-dismiss').click();assert not pg.locator('#toast').is_visible()
 pg.locator('.pq160-card details summary').first.click();pg.wait_for_function("printDetails160.has('active:j0')");pg.evaluate('show()');assert pg.locator('.pq160-card details').first.get_attribute('open') is not None
 # mock confirmation only; verifies action dispatch and result UI
 pg.evaluate('askConfirm=async()=>true');pg.locator('[data-action=printCancelAll160]').click();pg.wait_for_function("calls.some(c=>c.action==='printCancelAll160'&&c.confirmed)&&!busy");assert pg.locator('#printQueueJobs .pq160-card').count()==1;assert 'SENDING' in pg.locator('#printQueueJobs .pq160-card').inner_text();assert pg.locator('[data-action=printCancelAll160]').is_disabled()
 pg.evaluate("page='settings';settingsOpen='backup';show()")
 assert pg.locator('[data-id=precheck160]').count()==1;pg.locator('[data-id=precheck160]').click();pg.wait_for_function('backupPrecheck160?.data?.blocking===1&&!busy');assert pg.locator('.pq160-precheck').inner_text().find('Blocking print jobs: 1')>=0
 pg.evaluate("session.role='CASHIER';page='printHistory';show()");assert pg.locator('[data-action=printCancelAll160]').count()==0
 assert not errors,errors;print('PASS: 20 compact toolbar/top toast layouts, dismiss, persistent details, bulk dispatch, sending protection UI, backup precheck and cashier restriction (mock bridge)');b.close()
