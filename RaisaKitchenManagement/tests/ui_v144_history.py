"""Actual UI, mock native bridge; does not certify Android or server."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'").replace("case 'state':", "case 'orderHistory':{let rows=window.hist.filter(o=>(!q.type||q.type===o.type)&&!!o.historyArchivedAt===!!q.archived);r={ok:true,history:rows,historyCount:rows.length,historyPage:0,historySize:50};break}case 'historyExport':r={ok:true,count:2};break;case 'state':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.evaluate("window.hist=['DINE_IN','PICKUP','DELIVERY'].map((type,i)=>({id:'h'+i,type,queue:'10'+i,created:Date.now(),status:'PAID',total:10000,paid:10000,currency:'BDT',name:'Customer '+i,items:[{name:'Rice',qty:1,price:10000}],revision:1}));")
 pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#username').fill('test');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session && !busy');pg.evaluate("page='history';loadHistory()");pg.locator('.hist144-card').first.wait_for();assert pg.locator('.hist144-card').count()==3
 pg.locator('[data-action=hist144Type][data-id=DELIVERY]').click();pg.wait_for_function('!busy && hist144Type === "DELIVERY"');assert pg.locator('.hist144-card').count()==1
 pg.locator('.hist144-card').click();assert pg.locator('.hist144-card.chosen').count()==1
 pg.locator('[data-action=hist144View]').click();pg.locator('#hist144Detail').wait_for();assert 'Rice' in pg.locator('#hist144Detail').inner_text();pg.locator('#hist144Detail [data-action=quickClose]').click();pg.wait_for_function('!busy');pg.locator('[data-action=hist144Export]').click();pg.wait_for_function("calls.some(x=>x.action==='historyExport') && !busy");assert pg.evaluate("calls.find(x=>x.action==='historyExport').ids[0]==='h2'")
 count=0
 for th in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
  for width in [320,390,768,1440]:
   pg.set_viewport_size({'width':width,'height':844});pg.evaluate('(v)=>{theme=v;document.documentElement.dataset.theme=v;show()}',th)
   assert pg.locator('.hist144').evaluate('el=>el.scrollWidth<=el.clientWidth+1'),(th,width);count+=1
 pg.evaluate("state.orders=[{id:'d1',driver:'rider',type:'DELIVERY',status:'PAID',fulfillment:'PENDING',kitchen:'READY',total:10000,paid:10000,revision:1,currency:'BDT'}]");assert pg.evaluate("fulfillmentButtons(state.orders[0]).includes('driverStaffComplete')")
 pg.evaluate("page='reports';reportData={from:dateToday(),to:dateToday(),total:{},days:[],outstanding:0};hist144Type='';hist144Load(0,true)");pg.locator('.hist144-card').first.wait_for();assert pg.locator('.hist144-card').count()==3;assert pg.locator('#reportRange').count()==1
 assert not errs,errs;b.close();print(f'PASS: history filter, selection, view, export payload, staff completion button, {count} theme/viewport layout assertions (mock bridge)')
