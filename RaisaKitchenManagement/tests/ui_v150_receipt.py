from pathlib import Path
import ast,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'").replace("case 'state':","case 'printStudio':db.printStudio=q.data;break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('abc');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');pg.evaluate("page='settings';settingsOpen='printer';state.branding={restaurant:'রাইসা',address:'লাকসাম, কুমিল্লা',phone:'01816738876',footer:'ধন্যবাদ আসার জন্য'};show()")
 f=pg.locator('#printStudio145');f.wait_for();f.locator('[name=tagline]').fill('ওয়েলকাম টু বিরিয়ানি হাউজ');preview=f.locator('[data-studio-preview]');assert f.locator('[data-receipt150]').count()==5
 n=0
 for d in 'ABCDE':
  f.locator('[data-receipt150='+d+']').click();assert f.locator('[name=style]').input_value()==d
  for w in ['58','80']:
   f.locator('[name=previewWidth]').select_option(w)
   assert '1,600.00' in preview.inner_text() and '1,650.00' in preview.inner_text();assert 'Half' in preview.inner_text();assert 'receipt150-'+d in preview.get_attribute('class');assert preview.evaluate('e=>e.scrollWidth<=e.clientWidth+2'),(d,w)
   assert preview.locator('.receipt150-table').count()==int(d in 'AD' and w=='80');n+=1
   if w=='80' and os.getenv('RAISA_PREVIEW'):
    shot=b.new_page(viewport={'width':360,'height':900});shot.set_content('<div style="padding:12px;background:#dce2df">'+preview.evaluate('e=>e.outerHTML')+'</div>');shot.add_style_tag(content=(ROOT/'style.css').read_text());shot.locator('.receipt150').screenshot(path=os.getenv('RAISA_PREVIEW')+'/RAISA_150_Design_'+d+'.png');shot.close()
 f.locator('[data-receipt150=A]').click();f.locator('[name=qtyLeft]').uncheck();assert preview.locator('.receipt150-table b').first.inner_text()=='Item';f.locator('[name=qtyLeft]').check();assert preview.locator('.receipt150-table b').first.inner_text()=='Qty';f.locator('[name=unit]').uncheck();assert 'Rate' not in preview.locator('.receipt150-table').inner_text();f.locator('[name=unit]').check();f.locator('[name=customer_visible]').uncheck();assert '01712345678' not in preview.inner_text();f.locator('[name=customer_visible]').check()
 if os.getenv('RAISA_PREVIEW'):f.locator('.receipt150-choices').screenshot(path=os.getenv('RAISA_PREVIEW')+'/RAISA_150_Admin_Choices.png')
 f.locator('[data-receipt150=D]').click();f.locator('button[type=submit]').click();pg.wait_for_function("calls.some(x=>x.action==='printStudio'&&x.data.RECEIPT.slots[0].style==='D')&&!busy");assert not errors,errors
 print(f'PASS: {n} A-E paper previews, amount arithmetic, qty position, rate/customer toggles, admin save (mock Native)');b.close()
