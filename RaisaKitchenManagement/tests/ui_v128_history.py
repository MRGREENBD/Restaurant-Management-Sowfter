from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'").replace("case 'vat':","case 'presentationSettings':db.presentation={paymentLayout:q.paymentLayout,confirmationDesign:q.confirmationDesign,historyLayout:q.historyLayout,historyVisibility:q.historyVisibility};break;case 'orderHistory':r={ok:true,history:db.orders,historyCount:db.orders.length,historyPage:0,historySize:50};break;case 'vat':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)));pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.evaluate("db.presentation={paymentLayout:'C',confirmationDesign:'B',historyLayout:'B'};db.orders=[{id:'o',queue:'011',status:'PAID',type:'DINE_IN',tableName:'Table 1',waiter:'Admin',owner:'u',currency:'BDT',total:603000,paid:603000,method:'CASH',created:Date.now(),revision:1,kitchen:'SERVED',items:[{name:'Alfaham Mandi',qty:7,portion:'full'},{name:'Chicken Grill',qty:1,portion:'half'},{name:'Chicken Grill',qty:7,portion:'quarter'},{name:'Chicken Grill',qty:4,portion:'full'}],payments:[{method:'CASH',amount:603000,tendered:603000,change:0}],receiptState:'NOT_PRINTED',receiptMode:'PAPERLESS'}]");pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for()
 pg.evaluate("page='settings';show()")
 for k in 'ABC':
  pg.locator('#historyLayout').select_option(k);assert pg.locator('#historyLayoutPreview .history-layout-'+k).count()==1
  pg.locator('#presentationForm [type=submit]').click();pg.wait_for_function('(v)=>state.presentation?.historyLayout===v',arg=k);pg.wait_for_function('!busy')
 pg.evaluate("page='orders';show()")
 checks=0
 for k in 'ABC':
  for width in [320,390,720]:
   pg.set_viewport_size({'width':width,'height':844})
   for font in ['100','160']:
    pg.evaluate('([k,f])=>{state.presentation.historyLayout=k;document.documentElement.dataset.font=f;show()}',[k,font]);card=pg.locator('article.history-card');assert card.count()==1;assert card.locator('.history-method-cash').count()==1;assert card.locator('.history-method-bkash,.history-method-card').count()==0;assert card.locator('[data-action=savePdf],[data-action=bill]').count()==0;assert 'Change returned' not in card.inner_text();assert 'Due:' not in card.inner_text();assert card.evaluate('x=>x.scrollWidth<=x.clientWidth+1'),(k,width,font);checks+=1
 pg.evaluate("state.orders[0].payments=[{method:'CASH',amount:300000,tendered:320000,change:20000},{method:'BKASH',amount:200000},{method:'CARD',amount:103000}];show()")
 assert pg.locator('.history-method-cash,.history-method-bkash,.history-method-card').count()==3;assert 'Change returned' in pg.locator('article.history-card').inner_text()
 pg.evaluate("state.presentation.historyVisibility={share:false,print:false,drawer:false,refund:false,receipt:false,activity:false,quantity:false};show()")
 assert pg.locator('.history-action-grid,.history-qty,.receipt-state').count()==0
 pg.evaluate("state.presentation.historyVisibility={};state.presentation.historyLayout='B';page='history';loadHistory();undefined")
 pg.locator('#orderHistory .history-card').wait_for();assert pg.locator('#orderHistory [data-action=printPdf]').count()==1
 assert not errors,errors
 b.close();print(f'PASS: {checks} layout/width/font combinations; all 3 design settings save and preview; zero methods hidden, mixed and nonzero change shown, visibility, history pagination screen (mock bridge).')
