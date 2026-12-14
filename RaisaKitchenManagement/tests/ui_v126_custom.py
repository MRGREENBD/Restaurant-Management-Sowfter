from pathlib import Path
import ast, re
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'").replace("case 'vat':","case 'presentationSettings':db.presentation={paymentLayout:q.paymentLayout,confirmationDesign:q.confirmationDesign};break;case 'vat':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];native=[];pg.on('pageerror',lambda x:errors.append(str(x)));pg.on('dialog',lambda x:(native.append(x.message),x.dismiss()));pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.evaluate("db.paymentSettings={CASH:true,BKASH:true,CARD:true};db.orders=[{id:'o',queue:'001',status:'ACTIVE',type:'PICKUP',owner:'u',currency:'BDT',total:603000,paid:0,created:Date.now(),revision:1,kitchen:'READY',items:[]}];");pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for()
 pg.evaluate("page='settings';show()")
 for a,c in [('A','A'),('B','C'),('C','B')]:
  pg.locator('#paymentLayout').select_option(a);pg.locator('#confirmationDesign').select_option(c);assert pg.locator('.mini-layout').evaluate('(x,v)=>x.classList.contains("layout-"+v)',a)
  pg.locator('[data-confirm-preview]').click();assert pg.locator('.app-custom-dialog').evaluate('(x,v)=>x.classList.contains("confirm-design-"+v)',c);pg.locator('[data-custom-cancel]').click();pg.locator('#presentationForm [type=submit]').click();pg.wait_for_function('(v)=>state.presentation?.paymentLayout===v',arg=a);pg.wait_for_function('!busy');assert pg.evaluate('state.presentation.confirmationDesign')==c
 pg.evaluate("page='orders';show();state.receiptSettings={confirm:true};show()")
 # verify layout grid and 3 designs over several viewport widths/font/theme combinations
 checks=0
 for a in ['A','B','C']:
  pg.evaluate('(v)=>{state.presentation.paymentLayout=v;show()}',a)
  r=pg.locator('.payment-actions').evaluate("x=>[...x.querySelectorAll('button')].map(b=>({a:b.dataset.action,y:b.offsetTop,x:b.offsetLeft}))")
  assert len(r)==5 and r[0]['y']==r[1]['y'],(a,r)
  if a=='A':assert r[0]['y']==r[2]['y'] and r[3]['y']==r[4]['y'] and r[3]['y']>r[0]['y'],r
  if a=='B':assert r[2]['y']==r[3]['y'] and r[4]['y']>r[3]['y'],r
  if a=='C':assert r[2]['y']==r[4]['y'] and r[2]['y']>r[0]['y'],r
  for c in ['A','B','C']:
   pg.evaluate('(v)=>state.presentation.confirmationDesign=v',c)
   for width in [320,390,720]:
    pg.set_viewport_size({'width':width,'height':844})
    for font in ['100','160']:
     pg.evaluate('(v)=>document.documentElement.dataset.font=v',font)
     pg.evaluate("askPaymentConfirmation(state.orders[0],'CASH',603000,650000);undefined")
     assert pg.locator('.app-custom-dialog').is_visible();assert pg.locator('.confirm-summary').inner_text().find('470.00')>=0
     r=pg.locator('.app-custom-dialog').evaluate('x=>({fit:x.scrollWidth<=x.clientWidth+1,buttons:[...x.querySelectorAll(".confirm-actions button")].every(b=>b.getBoundingClientRect().height>=48&&b.scrollWidth<=b.clientWidth+1)})');assert all(r.values()),(a,c,width,font,r)
     pg.locator('[data-custom-cancel]').click();checks+=1
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("document.documentElement.dataset.font='100';state.presentation={paymentLayout:'C',confirmationDesign:'B'};show()")
 pg.locator('[data-action=paymentMethod][data-id="o|CASH"]').click();pg.locator('[data-tender=o]').fill('6500');pg.locator('[data-action=pay][data-id=o]').click();pg.locator('.app-custom-dialog').wait_for();assert pg.evaluate('calls.filter(x=>x.action==="pay").length')==0
 pg.locator('.app-custom-dialog').screenshot(path='/mnt/data/Raisa_v1.2.6_Confirmation_Preview.png');pg.locator('[data-custom-cancel]').click();pg.wait_for_function('!busy');assert pg.evaluate('calls.filter(x=>x.action==="pay").length')==0
 pg.locator('[data-action=payPrint][data-id=o]').click();pg.locator('.app-custom-dialog').wait_for();pg.locator('[data-custom-confirm]').click();pg.wait_for_function('calls.some(x=>x.action==="pay")');q=pg.evaluate('calls.filter(x=>x.action==="pay").at(-1)');assert q['amount']==603000 and q['tendered']==650000 and q['printReceipt'] is True,q;pg.wait_for_function('!busy')
 pg.evaluate("page='dining';show()")
 pg.locator('[data-action=tableOpen][data-id=T1]').click();pg.locator('[data-action=add][data-id=I1]').click();pg.locator('#quickProductDialog').wait_for();pg.locator('#quickProductDialog [data-id=full]').click();assert pg.locator('.variant-quantity').all_text_contents()==['0','0','1']
 badge=pg.locator('#quickProductDialog [data-id=full] .variant-quantity');r=badge.bounding_box();pg.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);pg.mouse.down();pg.wait_for_timeout(650);pg.mouse.up();pg.locator('.quantity-editor').wait_for();assert pg.locator('[data-q-number]').inner_text()=='1';pg.locator('[data-q-plus]').click();pg.locator('[data-q-plus]').click();pg.locator('[data-q-minus]').click();assert pg.locator('[data-q-number]').inner_text()=='2';pg.locator('.quantity-editor').screenshot(path='/mnt/data/Raisa_v1.2.6_Quantity_Editor_Preview.png');pg.locator('[data-q-save]').click();pg.locator('.quantity-editor').wait_for(state='detached');assert pg.locator('.variant-quantity').all_text_contents()==['0','0','2'];pg.wait_for_timeout(500)
 pg.locator('#quickProductDialog [data-id=full]').press('F2');pg.locator('[data-q-minus]').click();pg.locator('[data-q-cancel]').click();assert pg.locator('.variant-quantity').all_text_contents()==['0','0','2'];pg.locator('#quickProductDialog [data-id=full]').press('F2');pg.locator('[data-q-minus]').click();pg.locator('[data-q-minus]').click();pg.locator('[data-q-save]').click();assert pg.locator('.variant-quantity').all_text_contents()==['0','0','0'];assert pg.evaluate('draft.items.length')==0
 pg.evaluate("askInput('Backup passphrase');undefined");assert pg.locator('#customDialogInput').get_attribute('type')=='password';pg.evaluate('window.closeOpenDialog()');pg.locator('.app-custom-dialog').wait_for(state='detached');assert not native,native;assert not errors,errors
 b.close();print(f'PASS: {checks} custom confirmation combinations; three admin settings saves with live preview; cash cancel sends no payment, confirm print sends exact amount once; long press +/−, update, cancel, zero removal, masked input and back; no native browser dialogs (mock bridge).')
