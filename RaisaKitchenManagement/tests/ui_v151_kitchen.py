from pathlib import Path
import ast,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'").replace("case 'state':","case 'printStudio':db.printStudio=q.data;break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('abc');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');pg.evaluate("page='settings';settingsOpen='printer';state.branding={restaurant:'রাইসা',address:'লাকসাম, কুমিল্লা',phone:'01816738876'};state.printers=db.printers=[{id:'KITCHEN',width:384},{id:'RECEIPT',width:384}];show()")
 pg.locator('[data-studio-role]').select_option('KITCHEN');f=pg.locator('#printStudio145');preview=f.locator('[data-studio-preview]');assert f.locator('[data-receipt150]').count()==2;assert f.locator('[name=previewWidth]').input_value()=='58';assert 'Matches configured printer' in f.locator('[data-paper-width151]').inner_text();n=0
 for d in ['K1','K3']:
  f.locator('[data-receipt150='+d+']').click();assert f.locator('[name=style]').input_value()==d
  for w in ['58','80']:
   f.locator('[name=previewWidth]').select_option(w)
   for m in ['NEW','MODIFIED','CANCELLED','DUPLICATE','TEST']:
    f.locator('[name=kotPreview]').select_option(m);t=preview.inner_text();assert 'KOT #' in t;assert 'Biller: Rakib' in t;assert 'BDT' not in t;assert 'TOTAL' not in t;assert preview.locator('.kot151-warning').count()==int(m!='NEW');assert preview.evaluate('e=>e.scrollWidth<=e.clientWidth+2'),(d,w,m);n+=1
   f.locator('[name=kotPreview]').select_option('NEW')
   if os.getenv('RAISA_PREVIEW') and w=='58':
    shot=b.new_page(viewport={'width':360,'height':900});shot.set_content('<div style="padding:12px;background:#dce2df">'+preview.evaluate('e=>e.outerHTML')+'</div>');shot.add_style_tag(content=(ROOT/'style.css').read_text());shot.locator('.kot151').screenshot(path=os.getenv('RAISA_PREVIEW')+'/RAISA_151_'+d+'.png');shot.close()
 f.locator('[name=notes]').uncheck();assert 'Less spicy' not in preview.inner_text();f.locator('[name=notes]').check();f.locator('[name=qtyLeft]').uncheck();assert 'Chicken Mandi · Quarter × 3' in preview.inner_text();f.locator('[name=qtyLeft]').check();f.locator('[name=fontScale]').fill('125');f.locator('[name=threshold]').select_option('190');f.locator('button[type=submit]').click();pg.wait_for_function("calls.some(x=>x.action==='printStudio'&&x.data.KITCHEN.slots[0].style==='K3'&&x.data.KITCHEN.slots[0].fontScale===125&&x.data.KITCHEN.slots[0].threshold===190)&&!busy");assert not errors,errors
 pg.locator('[data-studio-role]').select_option('RECEIPT');assert f.locator('[name=previewWidth]').input_value()=='58';assert f.locator('[data-studio-preview] .mini151-name').count()==3;assert f.locator('[data-studio-preview] .mini151-amount').count()==3
 if os.getenv('RAISA_PREVIEW'):
  shot=b.new_page(viewport={'width':360,'height':900});shot.set_content('<div style="padding:12px;background:#dce2df">'+preview.evaluate('e=>e.outerHTML')+'</div>');shot.add_style_tag(content=(ROOT/'style.css').read_text());shot.locator('.mini151').screenshot(path=os.getenv('RAISA_PREVIEW')+'/RAISA_151_Mini_Receipt.png');shot.close()
 print(f'PASS: {n} kitchen previews, configured width, mandatory warnings, no prices, notes/quantity, calibration save and mini receipt layout (mock Native)');b.close()
