from pathlib import Path
import ast,os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy')
 pg.evaluate('''page='driverOps';driverControlOwner=session.user;driverControlTab='settlement';settlementReset166();settlementTab166='history';settlementData166={rows:[],riders:[],history:[{queue:'010',driver:'r1',driverName:'del',amount:260000,time:Date.now(),actor:'629815be-0d19-45fa-a184-2ea1dc63ba3f',actorName:'admin',batch:'f8ab5779-897a-4e89-bb2e-5d14363344f2',settlementRef:'ST-F8AB5779897A',methodName:'Cash'},{queue:'004',driver:'r1',driverName:'del',amount:213000,time:Date.now(),actor:'629815be-0d19-45fa-a184-2ea1dc63ba3f',batch:'a8a48bde-6a7f-4902-9382-c22731778524',settlementRef:'ST-A8A48BDE6A7F',methodName:'Cash'}]};''')
 n=0
 for lng in ['en','bn']:
  for themeName in ['light','dark']:
   for w in [320,390,768,1280]:
    pg.set_viewport_size({'width':w,'height':844});pg.evaluate('''([l,t])=>{lang=l;theme=t;show()}''',[lng,themeName]);f=pg.locator('.settlement166');text=f.inner_text();assert 'ST-F8AB5779897A' in text and 'ST-A8A48BDE6A7F' in text and 'admin' in text,text;assert '629815be-0d19' not in text and 'f8ab5779-897a' not in text;assert ('Unknown user' if lng=='en' else 'অজানা ইউজার') in text;assert f.evaluate('el=>el.scrollWidth<=el.clientWidth+2'),w;n+=1
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("lang='en';theme='light';show()");pg.locator('.settlement-row166').first.screenshot(path=os.environ.get('RAISA_HISTORY_SCREEN','/mnt/data/RAISA_172_History_Preview.png'));assert not errors,errors;b.close()
 print(f'PASS: {n} history layout/name/reference checks (Chromium/mock bridge)')
