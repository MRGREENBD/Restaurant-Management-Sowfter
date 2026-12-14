"""Actual checkout and studio UI, mock native bridge (not Android)."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
mock=mock.replace("case 'state':", "case 'customerLookup':r={ok:true,suggestions:[{phone:'01712345678',name:'Rahim',address:'House 12'}]};break;case 'printStudio':db.printStudio=q.data;break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(4000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('abc');pg.locator('#login button').click();pg.wait_for_function('session && !busy')
 for st in ['A','B','C']:
  if pg.locator('#toast.visible .toast-dismiss').count(): pg.locator('#toast.visible .toast-dismiss').click()
  pg.evaluate("st=>{state.printStudio=studioConfig();state.printStudio.pickup=st;draft=fresh();draft.type='PICKUP';page='new';show();}",st)
  assert pg.locator('#searchFood').is_visible();assert pg.locator('.customer-gated').count()==0;assert pg.locator('#customerPhone').count()==0
  pg.evaluate("draft.items=[{line:'l',item:'I1',name:'Chicken Grill',portion:'quarter',qty:1,price:8000,note:''}];show()")
  pg.locator('[data-action=submit]').click();d=pg.locator('dialog.pickup145');d.wait_for();assert ('pickup-style-'+st) in d.get_attribute('class')
  assert d.locator('.confirm-actions button').count()==2
  assert d.locator('[data-address-panel]').is_hidden()
  d.locator('[data-address-toggle]').click();assert d.locator('[data-address-panel]').is_visible();d.locator('[name=address]').fill('test address');d.locator('[data-address-toggle]').click();assert d.locator('[data-address-panel]').is_hidden();assert d.locator('[name=address]').input_value()=='test address'
  if st=='A':
   d.locator('[name=phone]').fill('017');d.locator('button.saved-address-choice').wait_for();d.locator('button.saved-address-choice').click();assert d.locator('[name=name]').input_value()=='Rahim';d.locator('[data-pickup-back]').click();pg.wait_for_function('!busy');assert pg.evaluate('draft.items.length===1 && !draft.phone')
  elif st=='B':
   d.locator('[name=phone]').fill('017');d.locator('button[type=submit]').click();assert d.locator('[data-pickup-error]').inner_text();d.locator('[name=phone]').fill('');d.locator('button[type=submit]').click();pg.wait_for_function("calls.some(x=>x.action==='order' && x.type==='PICKUP' && !x.phone) && !busy")
  else:
   d.locator('[name=name]').fill('Walk in');d.locator('button[type=submit]').click();pg.wait_for_function("calls.some(x=>x.action==='order' && x.name==='Walk in' && !x.phone) && !busy")
 print('PASS: 3 pickup styles, optional checkout, lookup, back, invalid phone, blank continue and name-only order',flush=True)
 pg.evaluate("page='dining';state.presentation={...state.presentation,headerStyle:'MINIMAL'};render()")
 for w in [320,390,768,1440]:
  pg.set_viewport_size({'width':w,'height':844});pg.locator('[data-action=moreMenu]').click();assert pg.locator('#smartHeaderPanel').is_visible();assert pg.locator('.shell').is_hidden();assert pg.locator('.smart-header').bounding_box()['height']>=830;assert pg.locator('#smartHeaderPanel').evaluate('e=>e.scrollWidth<=e.clientWidth+2');pg.locator('[data-page-search146]').fill('customers');assert pg.locator('#smartHeaderPanel [data-id=customers]').is_visible();pg.locator('[data-action=moreMenu]').click();assert pg.locator('.shell').is_visible()
 print('PASS: full-screen page navigation / search / collapse at 4 widths',flush=True)
 pg.evaluate("page='settings';settingsOpen='printer';show()")
 f=pg.locator('#printStudio145');f.wait_for();f.locator('[name=shop]').fill('Premium Kitchen');f.locator('[name=shop_align]').select_option('right');assert 'Premium Kitchen' in f.locator('[data-studio-preview]').inner_text();assert f.locator('[data-studio-preview] .studio145-line').first.evaluate("e=>e.style.textAlign")=='right';f.locator('[data-studio-block=total] [data-studio-move=\"-1\"]').click();assert pg.evaluate("readStudio(document.querySelector('#printStudio145')).order.indexOf('total')===8");f.locator('button[type=submit]').click();pg.wait_for_function("calls.some(x=>x.action==='printStudio') && !busy");assert pg.evaluate("calls.filter(x=>x.action==='printStudio').at(-1).data.RECEIPT.slots[0].shop==='Premium Kitchen'")
 pg.locator('[data-studio-role]').select_option('KITCHEN');assert pg.locator('[name=biller_visible]').is_disabled();assert pg.locator('[name=biller_visible]').is_checked();assert 'Biller:' in pg.locator('[data-studio-preview]').inner_text()
 pg.locator('[data-studio-role]').select_option('A4');assert pg.locator('[name=total_visible]').is_disabled();assert pg.locator('[name=payment_visible]').is_checked();pg.locator('[name=pdfEnabled]').check();pg.locator('#printStudio145 [name=total_align]').select_option('center');pg.locator('#printStudio145 button[type=submit]').click();pg.wait_for_function("calls.some(x=>x.action==='printStudio'&&x.data.pdfEnabled&&x.data.A4.slots[0].blocks.total.align==='center')&&!busy");print('PASS: independent A4 template settings and required financial fields (mock bridge)',flush=True)
 count=0
 for theme in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
  for w in [320,390,768,1440]:
   pg.set_viewport_size({'width':w,'height':844});pg.evaluate('(v)=>{window.theme=v;document.documentElement.dataset.theme=v}',theme)
   assert pg.locator('.print-studio145').evaluate('e=>e.scrollWidth<=e.clientWidth+2'),(theme,w);count+=1
 print('PASS: print studio preview, ordering, save payload, KOT mandatory biller, '+str(count)+' viewport overflow checks',flush=True)
 assert not errors,errors;b.close()
