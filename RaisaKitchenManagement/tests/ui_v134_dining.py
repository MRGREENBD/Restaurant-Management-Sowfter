"""Chromium with mock Native bridge: real long press, modal geometry, transfer payloads and permissions."""
from pathlib import Path
import ast, re, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
mock=mock.replace("case 'state':", """case 'serviceControls':db.serviceControls=q;break;case 'serviceTransfer':{let o=db.orders.find(x=>x.id===q.id);Object.assign(o,{type:q.type,table:q.type==='DINE_IN'?q.table:'',tableName:q.type==='DINE_IN'?db.tables.find(x=>x.id===q.table).name:'',phone:q.phone,address:q.address,deliveryCharge:q.expectedDeliveryCharge,total:q.expectedTotal,revision:o.revision+1});r.order=o;break;}case 'state':""")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.evaluate("""db.tables.push({id:'T2',name:'Table 2',seats:4},{id:'T3',name:'Table 3',seats:2});db.orders=[{id:'o',queue:'022',type:'DINE_IN',table:'T1',tableName:'Table 1',owner:'u',waiter:'Admin',revision:1,status:'ACTIVE',kitchen:'READY',currency:'BDT',subtotal:180000,total:180000,paid:0,created:Date.now(),items:[{line:'l1',item:'I1',name:'Chicken Grill',qty:2,price:90000,portion:'full'}]}];db.serviceControls={layout:'C',names:{DINE_IN:{en:'Dining',bn:'ডাইনিং'},PICKUP:{en:'Pickup',bn:'পিকআপ'},DELIVERY:{en:'Delivery',bn:'ডেলিভারি'}},actions:{}};db.deliveryChargeSettings={enabled:true,mode:'FIXED',fixed:6000};""")
 pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.evaluate("page='dining';show()")
 assert pg.locator('.service-dining,.service-stats').count()==0
 tile=pg.locator('[data-action=tableOpen][data-id=T1]');assert 'KOT #022' in tile.inner_text() and 'Admin' not in tile.inner_text() and 'Queue' not in tile.inner_text()
 tile.click();assert pg.evaluate('page')=='detail';assert pg.locator('#tableQuickDialog').count()==0;pg.evaluate("page='dining';show()")
 tile.click(delay=650);dlg=pg.locator('#tableQuickDialog');dlg.wait_for();assert pg.evaluate('page')=='dining';assert dlg.evaluate('d=>d.matches(":modal")');assert dlg.evaluate('d=>Math.abs(d.getBoundingClientRect().left+d.offsetWidth/2-innerWidth/2)<3&&Math.abs(d.getBoundingClientRect().top+d.offsetHeight/2-innerHeight/2)<3&&d.offsetHeight<innerHeight*.6');pg.keyboard.press('Escape');dlg.wait_for(state='detached');pg.wait_for_timeout(500)
 # Short press vs movement cancellation.
 box=tile.bounding_box();pg.mouse.move(box['x']+20,box['y']+20);pg.mouse.down();pg.mouse.move(box['x']+42,box['y']+20);pg.wait_for_timeout(600);assert dlg.count()==0;pg.mouse.up();pg.evaluate("page='dining';show()")
 count=0
 for th in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
  for width,font in [(320,160),(390,100),(1024,100)]:
   pg.set_viewport_size({'width':width,'height':844});pg.evaluate('([v,f])=>{theme=v;document.documentElement.dataset.theme=v;document.documentElement.dataset.font=f;show()}',[th,str(font)])
   for layout in 'ABC':
    pg.evaluate('v=>{state.serviceControls.layout=v;showTableQuick("o")}',layout);assert dlg.is_visible();assert dlg.evaluate('d=>d.scrollWidth<=d.clientWidth+1'),(th,width,font,layout);assert dlg.locator('.table-quick-action').count()==7;assert dlg.evaluate('d=>d.offsetHeight<=innerHeight*.89&&Math.abs(d.getBoundingClientRect().top+d.offsetHeight/2-innerHeight/2)<3')
    if th=='emerald' and width==390 and layout=='C' and os.getenv('RAISA133_PREVIEW'):pg.screenshot(path='/mnt/data/RAISA_1.3.3_Table_Preview.png')
    pg.keyboard.press('Escape');dlg.wait_for(state='detached');count+=1
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("theme='emerald';document.documentElement.dataset.theme='emerald';document.documentElement.dataset.font='100';state.serviceControls.actions.bill=false;showTableQuick('o')");assert dlg.locator('[data-action=bill]').count()==0;pg.keyboard.press('Escape');dlg.wait_for(state='detached')
 pg.evaluate("state.serviceControls.actions={};session.role='CASHIER';page='detail';selectedOrder='o';show()")
 directions=[('DINE_IN','PICKUP'),('PICKUP','DELIVERY'),('DELIVERY','DINE_IN'),('DINE_IN','DELIVERY'),('DELIVERY','PICKUP'),('PICKUP','DINE_IN')]
 for src,dst in directions:
  assert pg.evaluate('state.orders[0].type')==src
  pg.locator('[data-action=serviceTransfer][data-id=o]').click();form=pg.locator('#serviceTransferForm');form.wait_for();form.locator('[name=type]').select_option(dst)
  if dst=='DINE_IN':form.locator('[name=table]').select_option('T2')
  else:
   form.locator('[name=phone]').fill('01775017013')
   if dst=='DELIVERY':form.locator('[name=address]').fill('Dhaka')
  form.locator('button').click();form.wait_for(state='detached');pg.wait_for_function('x=>state.orders[0].type===x',arg=dst)
  q=pg.evaluate("calls.filter(x=>x.action==='serviceTransfer').at(-1)");assert q['type']==dst and q['expectedDeliveryCharge']==(6000 if dst=='DELIVERY' else 0) and q['expectedTotal']==(186000 if dst=='DELIVERY' else 180000),q
  assert pg.evaluate("state.orders[0].queue==='022'&&state.orders[0].kitchen==='READY'")
 pg.evaluate("state.serviceControls.cashier=false;show()");assert pg.locator('[data-action=serviceTransfer]').count()==0
 pg.evaluate("session.role='ADMIN';page='settings';settingsOpen='dining';show()");f=pg.locator('#serviceControlsForm');assert f.is_visible();f.locator('[name=en_DINE_IN]').fill('Dine In');f.locator('[name=en_PICKUP]').fill('Takeaway');f.locator('[name=en_DELIVERY]').fill('Home Delivery');f.locator('[name=bn_DINE_IN]').fill('বসে খাওয়া');f.locator('[name=bn_PICKUP]').fill('পার্সেল');f.locator('[name=bn_DELIVERY]').fill('হোম ডেলিভারি');f.locator('[name=layout]').select_option('B');f.locator('button').click();pg.wait_for_function("state.serviceControls.names.DINE_IN.en==='Dine In'");assert 'Dine In' in pg.locator('nav').inner_text();pg.evaluate("lang='bn';render()");assert 'বসে খাওয়া' in pg.locator('nav').inner_text()
 assert not errors,errors;b.close()
print(f'PASS: {count} layout/theme/viewport combinations; true 650ms long press, normal tap, drag cancel, centered modal, visibility, six transfer request payloads, role gate, bilingual settings. Native bridge mocked.')
