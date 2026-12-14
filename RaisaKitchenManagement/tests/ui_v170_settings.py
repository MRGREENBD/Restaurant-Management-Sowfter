from pathlib import Path
import ast,os,json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':320,'height':820},is_mobile=True,has_touch=True);pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');
 pg.evaluate('''()=>{session.user='u0';state.users=[{id:'u0',username:'admin',role:'ADMIN'},{id:'r1',username:'very-long-rider-username',role:'DRIVER'}];state.orders=['PICKUP','DELIVERY','DINING'].map((type,i)=>({id:'o'+i,queue:'010'+i,type,status:'PAID',fulfillment:'PENDING',kitchen:'READY',total:130000,paid:130000,due:0,currency:'BDT',created:Date.now(),items:[{line:'l1',item:'I1',name:'Chicken Mandi',qty:2,price:65000,portion:'half'}],revision:1,method:'CASH',name:'Sample',phone:'01712345678',address:'Long address in Bangladesh',driver:'r1',assignment:'a',table:'T1'}));state.driverCount=11;state.presentation={compactApp:true,headerStyle:'MINIMAL',smartCollapse:true};window.auditOrders=state.orders;window.auditReport={riders:[{id:'r1',name:'Rider 01'}],rows:[{id:'a',queue:'015',driver:'r1',driverName:'Rider 01',day:dateToday(),total:52000,prepaid:0,collected:52000,settled:0,cashDue:52000,shortDue:0,revision:3,eligible:true}],history:[]};}''')

 results=[]
 for w in [320,390,768,1280]:
  pg.set_viewport_size({'width':w,'height':820})
  for lng in ['en','bn']:
   for f in [100,160]:
    results+=pg.evaluate("""([lng,f])=>{lang=lng;fontScale=f;theme=f===160?'emerald':'light';page='settings';session.role='ADMIN';show();let keys=[...document.querySelectorAll('[data-setting-tile]')].map(x=>x.dataset.settingTile),out=[];for(let key of keys){settingsOpen=key;show();let g=document.querySelector('.settings-group[data-settings-key='+key+']');if(!g||g.hidden)continue;let w=document.documentElement.clientWidth,sw=document.documentElement.scrollWidth;let bad=[...g.querySelectorAll('label.check')].filter(x=>x.clientWidth&&x.scrollWidth>x.clientWidth+3).map(x=>x.innerText.slice(0,90));out.push({key,w,sw,lng,f,bad});}return out;}""",[lng,f])
 bad=[x for x in results if x['sw']>x['w']+3 or x['bad']];print('Settings checks',len(results),'failures',len(bad),'errors',errors);print(json.dumps(bad,ensure_ascii=False));b.close()
