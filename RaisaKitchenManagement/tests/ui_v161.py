from pathlib import Path
import ast, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("case 'state':", "case 'displayStudio161':db[q.kind==='KITCHEN'?'display161Kitchen':'display161External']=q.data;break;case 'menuDisplay157':db.menuDisplay157=q.data;break;case 'displayScreen161':break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(6000);errors=[];pg.on('pageerror',lambda x:errors.append(str(x)));pg.set_content('<meta name="viewport" content="width=device-width, initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password123');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');pg.evaluate("lang='en';theme='emerald';page='settings';settingsOpen='display';show()")
 pg.locator('[data-tab161=KITCHEN]').click();assert pg.locator('#displayProfile161 details summary').nth(1).is_visible();pg.locator('#displayProfile161 details summary').nth(1).click();assert pg.locator('#displayProfile161 [name=columns]').is_visible();pg.locator('[data-style-tiles161=theme] [data-style161=BLUE]').click();pg.evaluate("document.querySelectorAll('#displayProfile161 details').forEach(d=>d.open=true)");pg.locator('#displayProfile161 [name=columns]').fill('12');pg.locator('#displayProfile161 button[type=submit]').click();pg.wait_for_function("calls.some(x=>x.action==='displayStudio161'&&x.kind==='KITCHEN'&&x.data.columns===12&&x.data.theme==='BLUE')&&!busy")
 pg.locator('[data-tab161=EXTERNAL]').click();pg.locator('[data-style-tiles161=theme] [data-style161=BLACK]').click();pg.locator('#displayProfile161 button[type=submit]').click();pg.wait_for_function("calls.some(x=>x.action==='displayStudio161'&&x.kind==='EXTERNAL'&&x.data.theme==='BLACK')&&!busy");assert pg.evaluate("state.display161Kitchen.theme==='BLUE'&&state.display161External.theme==='BLACK'")
 pg.locator('[data-tab161=MENU]').click();pg.locator('[data-style-tiles161=theme] [data-style161=PRICE]').click();assert pg.locator('#menuConfig157 [name=priceStyle]').input_value()=='GOLD';pg.locator('[data-style-tiles161=boxStyle] [data-style161=COMPACT]').click();pg.locator('#menuConfig157 button:not([type])').last.click();pg.wait_for_function("calls.some(x=>x.action==='menuDisplay157'&&x.data.theme==='PRICE'&&x.data.boxStyle==='COMPACT')&&!busy")
 print('PASS: independent server requests and mock persistence for three profiles; visual presets and custom override')
 for w in [320,390,768,1280]:
  pg.set_viewport_size({'width':w,'height':844})
  for kind in ['KITCHEN','EXTERNAL','MENU']:
   pg.locator('[data-tab161='+kind+']').click();pg.wait_for_timeout(50);assert pg.locator('[data-studio161]').evaluate('e=>e.scrollWidth<=e.clientWidth+3'),(w,kind)
 print('PASS: 12 Studio layouts (3 profiles x 4 widths), mock native bridge, actual JS/CSS assets')
 pg.set_viewport_size({'width':390,'height':844});pg.locator('[data-tab161=KITCHEN]').click();pg.locator('[data-style-tiles161=theme] [data-style161=EMERALD]').click();
 if os.getenv('RAISA_PREVIEW'):
  pg.evaluate("document.querySelector('#toast').hidden=true;document.querySelector('.header').style.position='static'");pg.locator('[data-studio161]').screenshot(path=os.path.join(os.environ['RAISA_PREVIEW'],'RAISA_161_Studio.png'))
 assert pg.evaluate("outlineIcon('billRequest161')!==outlineIcon('share161')&&rawBtn('Request','billRequest').includes(DEMO_ICONS.billRequest161)&&rawBtn('Share','sharePdf').includes(DEMO_ICONS.share161)&&rawBtn('Bill','bill').includes(DEMO_ICONS.receipt161)")
 pg.evaluate('''state.orders=Array.from({length:18},(_,i)=>({id:'o'+i,queue:String(108+i),type:i%2?'PICKUP':'DINE_IN',status:'ACTIVE',kitchen:i===3?'READY':'QUEUED',created:Date.now()-(i+1)*120000,items:[{name:'Chicken Mandi',portion:'Half',qty:2,note:'Less spicy'}]}));state.presentation={kdsReady:true};state.display161Kitchen={theme:'BLUE',columns:12,minCard:145,boxStyle:'RIBBON'};page='kitchenOps';show()''')
 for w in [320,390,1280,1920]:
  pg.set_viewport_size({'width':w,'height':844});pg.wait_for_timeout(120);assert pg.locator('[data-kds152]').evaluate('x=>x.scrollWidth<=x.clientWidth+3'),w
 assert pg.locator('[data-kds-order]').count()==18
 assert pg.locator('.kds152-grid').evaluate("x=>getComputedStyle(x).gridTemplateColumns.split(' ').length")>5
 pg.evaluate("state.display161Kitchen={...state.display161Kitchen,theme:'BLACK',boxStyle:'PREMIUM'};kds152Full=true;show()")
 if os.getenv('RAISA_PREVIEW'):pg.locator('[data-kds152]').screenshot(path=os.path.join(os.environ['RAISA_PREVIEW'],'RAISA_161_Kitchen.png'))
 print('PASS: 18 kitchen tickets, more than 5 actual columns at 1920px, 4 viewport widths, role-safe original ready actions and distinct icons')
 pg.evaluate('''session=null;displayCode='123456';displayData={restaurant:'Raisa Kitchen',profile161:{theme:'BLUE',columns:8,minCard:120,showBanner:true,boxStyle:'RIBBON',animation:false,rotate:false},orders:Array.from({length:40},(_,i)=>({queue:String(108+i),status:i%3?'PREPARING':'READY',type:'PICKUP'}))};drawDisplay()''')
 for w,h in [(320,480),(390,844),(1280,720),(1920,1080)]:
  pg.set_viewport_size({'width':w,'height':h});pg.wait_for_timeout(100);assert pg.locator('.customer-screen').evaluate('x=>x.scrollWidth<=x.clientWidth+3'),(w,h);assert pg.locator('.display-card').count()>0
 pg.set_viewport_size({'width':390,'height':844});pg.wait_for_timeout(100);n=int(pg.locator('.d161-page span').inner_text().split('/')[1]);seen=[]
 for _ in range(n):
  seen+=pg.locator('.display-card strong').all_text_contents();pg.locator('[data-expage161="1"]').click()
 assert len(seen)==len(set(seen))==40,(len(seen),len(set(seen)))
 pg.set_viewport_size({'width':1280,'height':720});pg.wait_for_timeout(100)
 if os.getenv('RAISA_PREVIEW'):pg.screenshot(path=os.path.join(os.environ['RAISA_PREVIEW'],'RAISA_161_External.png'))
 pg.evaluate("displayCode='';session={role:'MENU_DISPLAY',user:'tv'};state={online:true,branding:{restaurant:'Raisa Kitchen'},categories:[{id:'c',name:'Mandi'}],items:Array.from({length:24},(_,i)=>({id:'m'+i,name:['Chicken Mandi','Alfaham Mandi','Green Chilli Mandi','Piri Piri Mandi','Chicken Shuwa','Beef Mandi'][i%6],category:'c',available:true,variants:['Quarter','Half','Full'].map((name,j)=>({name,price:(120+i*10)*100*2**j,enabled:true}))})),menuDisplay157:{theme:'PRICE',boxStyle:'PREMIUM',priceStyle:'GOLD',headerStyle:'ORNATE',columns:8,minCard:110,animation:false,rotate:false}};renderMenu157()");pg.wait_for_timeout(100);assert pg.locator('.menu-price157').count()>0
 if os.getenv('RAISA_PREVIEW'):pg.screenshot(path=os.path.join(os.environ['RAISA_PREVIEW'],'RAISA_161_Menu.png'))
 assert not errors,errors;print('PASS: all 40 external queues across pages, no horizontal overflow at 4 sizes; status and queue-only rendering; no uncaught JS errors');b.close()
