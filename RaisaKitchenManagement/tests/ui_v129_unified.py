"""Actual UI regression, Chromium + mocked Android Native bridge."""
from pathlib import Path
import ast,re,os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
def lum(s):
 v=[int(x)/255 for x in re.findall(r'\d+',s)[:3]]; return sum((n/12.92 if n<=.04045 else ((n+.055)/1.055)**2.4)*w for n,w in zip(v,[.2126,.7152,.0722]))
def contrast(a,b):
 x,y=sorted([lum(a),lum(b)]);return (y+.05)/(x+.05)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.evaluate("db.presentation={paymentLayout:'C',confirmationDesign:'B',historyLayout:'B'};db.orders=[{id:'o',queue:'011',status:'PAID',type:'DINE_IN',tableName:'Table 1',waiter:'Admin',owner:'u',currency:'BDT',total:603000,paid:603000,method:'SPLIT',created:Date.now(),revision:1,kitchen:'SERVED',items:[{name:'Alfaham Mandi',qty:7,portion:'full'},{name:'Chicken Grill',qty:1,portion:'half'},{name:'Chicken Grill',qty:7,portion:'quarter'},{name:'Chicken Grill',qty:4,portion:'full'}],payments:[{method:'CASH',amount:300000,tendered:300000,change:0},{method:'BKASH',amount:200000},{method:'CARD',amount:103000}],receiptState:'NOT_PRINTED',receiptMode:'PAPERLESS'}]")
 pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.evaluate("page='orders';show()")
 # Compare against actual rendered surface colors (not the declared token strings).
 js='''x=>{let fg=getComputedStyle(x).color,bg;for(let a=x;a;a=a.parentElement){bg=getComputedStyle(a).backgroundColor;if(bg!=='rgba(0, 0, 0, 0)'&&bg!=='transparent')break}return [fg,bg]}'''
 def check(loc,desc):
  for item in loc.all():
   if item.is_visible():
    pair=item.evaluate(js);assert contrast(*pair)>=4.5,(desc,pair,item.inner_text()[:90])
 themes=['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite'];h=d=0
 for th in themes:
  pg.evaluate('v=>{theme=v;document.documentElement.dataset.theme=v}',th)
  for font in ['100','160']:
   pg.evaluate('f=>document.documentElement.dataset.font=f',font)
   for k in 'ABC':
    pg.evaluate('k=>{state.presentation.historyLayout=k;show()}',k)
    card=pg.locator('article.history-card');assert card.count()==1
    same=card.evaluate('''x=>{let probe=document.createElement('div');probe.style.background='var(--'+(x.classList.contains('history-layout-A')?'bg':'paper')+')';document.body.append(probe);let ok=getComputedStyle(x).backgroundColor===getComputedStyle(probe).backgroundColor;probe.remove();return ok}''');assert same,(th,k,font,'history surface')
    check(card.locator('.history-ident strong,.history-total strong,.history-money-row span,.history-money-row strong,.history-action-grid button,.history-item span,.history-item b'),'history '+th+k+font)
    assert card.evaluate('x=>x.scrollWidth<=x.clientWidth+1'),(th,k,font);h+=1
    pg.evaluate('k=>{askPaymentConfirmation({total:603000,paid:0,currency:"BDT"},"CASH",603000,650000,k);}',k)
    dlg=pg.locator('.app-custom-dialog');assert dlg.is_visible()
    assert dlg.evaluate('''x=>{let p=document.createElement('div');p.style.background='var(--'+(x.classList.contains('confirm-design-B')?'bg':'paper')+')';document.body.append(p);let ok=getComputedStyle(x).backgroundColor===getComputedStyle(p).backgroundColor;p.remove();return ok}'''),(th,k,font,'dialog surface')
    check(dlg.locator('h2,p,.confirm-value span,.confirm-value strong,.confirm-actions button'),'confirm '+th+k+font)
    assert dlg.evaluate('x=>x.scrollWidth<=x.clientWidth+1'),(th,k,font)
    if os.getenv('RAISA129_PREVIEW') and th=='royal' and font=='100' and k=='B':dlg.screenshot(path='/mnt/data/Raisa_v1.2.9_Royal_Confirmation.png')
    pg.locator('[data-custom-cancel]').click();d+=1
    if os.getenv('RAISA129_PREVIEW') and th=='emerald' and font=='100' and k=='B':card.screenshot(path='/mnt/data/Raisa_v1.2.9_Emerald_History.png')
 # Verify custom accent and automatic contrasting ink across the 3 confirm styles.
 custom=0
 for th in ['emerald','pearl','royal']:
  pg.evaluate('v=>{theme=v;document.documentElement.dataset.theme=v}',th)
  for color in ['#000000','#ffffff','#808080','#ffcc00','#cc2277']:
   pg.evaluate('v=>{customColor=v;applyCustom();askConfirm("Test custom accent");}',color);check(pg.locator('[data-custom-confirm]'),th+color);pg.locator('[data-custom-cancel]').click();custom+=1
 pg.evaluate("toast('Payment saved');")
 assert pg.locator('#toast .toast-symbol').count()==1;check(pg.locator('#toast .toast-message'),'toast');pg.locator('#toast .toast-dismiss').click();assert not pg.locator('#toast').is_visible()
 pg.evaluate("toast('Connection lost',true)");check(pg.locator('#toast .toast-message'),'error toast');pg.locator('#toast .toast-dismiss').click()
 assert not errors,errors;b.close();print(f'PASS: {h} history and {d} confirmation theme/layout/font combinations, surface matching, text contrast >=4.5:1 for selected components, {custom} custom accents, toast dismiss and error state (mock bridge).')
