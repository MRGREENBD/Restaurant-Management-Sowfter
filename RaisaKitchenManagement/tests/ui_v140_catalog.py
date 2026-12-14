"""Actual app.js and CSS with a simulated Native bridge, not Android or real Engine."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
mock=mock.replace("case 'vat':", "case 'catalogOrder':{let a=q.kind==='category'?db.categories:db.items;for(let [i,id] of q.after.entries())a.find(x=>x.id===id).sortPosition=i;break}case 'catalogToggle':{db.items.find(x=>x.id===q.id).available=q.available;break}case 'catalogBulk':{for(let row of q.rows){let x=db.items.find(x=>x.id===row.id);x.variants=row.variants.map(v=>({...v,price:Math.round(v.price*(10000+q.bps)/10000)}));}break}case 'vat':")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.set_default_timeout(5000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0');pg.evaluate("db.categories.push({id:'C2',name:'Chicken',parent:'C1'},{id:'C3',name:'Drinks',parent:''});db.items.push({id:'I2',name:'Mandi',category:'C1',currency:'BDT',available:true,quarter:10000,half:20000,full:30000},{id:'I3',name:'Special chicken',category:'C2',currency:'BDT',available:true,quarter:30000,half:50000,full:70000});")
 pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');pg.evaluate("page='menu';render()")
 assert pg.locator('[data-catalog-id=C1] > .catalog-children > [data-catalog-id=C2]').count()==1
 assert pg.locator('[data-catalog-id=C3] > .catalog-products').inner_text()=='No products'
 assert pg.locator('[data-catalog-id=C1] > .catalog-products > [data-catalog-id=I1]').count()==1
 pg.locator('#catalogSearch').fill('Special chicken');assert not pg.locator('[data-catalog-id=I1]').is_visible();assert pg.locator('[data-catalog-id=I3]').is_visible();assert not pg.locator('[data-catalog-id=C3]').is_visible();pg.locator('#catalogSearch').fill('')
 pg.locator('[data-action=catalogUp][data-id="item|I2"]').click();pg.wait_for_function("!busy&&calls.some(q=>q.action==='catalogOrder')");assert pg.evaluate("catalogOrderItems().filter(x=>x.category==='C1').map(x=>x.id).join(',')==='I2,I1'")
 assert pg.evaluate("calls.find(q=>q.action==='catalogOrder').before.join(',')==='I1,I2'")
 pg.locator('[data-action=catalogToggle][data-id=I1]').click();pg.wait_for_function("!busy&&db.items.find(x=>x.id==='I1').available===false")
 pg.locator('[data-action=catalogAddItem][data-id=C3]').click();assert pg.locator('#item [name=category]').input_value()=='C3'
 pg.locator('[data-action=editItem][data-id=I2]').click();assert pg.locator('#item [name=id]').input_value()=='I2'
 pg.locator('[data-catalog-select=I1]').check();pg.locator('[data-catalog-select=I2]').check();pg.locator('[data-action=catalogBulk]').click();pg.locator('#customDialogInput').fill('10');pg.locator('[data-custom-confirm]').click();pg.locator('[data-custom-confirm]').click();pg.wait_for_function("!busy&&calls.some(q=>q.action==='catalogBulk')");assert pg.evaluate("db.items.find(x=>x.id==='I2').variants[0].price===11000")
 n=0
 for theme in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
  for width,font in [(320,160),(390,100),(1024,100)]:
   pg.set_viewport_size({'width':width,'height':844});pg.evaluate('([v,f])=>{document.documentElement.dataset.theme=v;document.documentElement.dataset.font=f;show()}',[theme,str(font)]);assert pg.locator('.catalog-product,.catalog-category').evaluate_all('xs=>xs.every(x=>x.scrollWidth<=x.clientWidth+2)'),(theme,width,font);n+=1
 assert not errors,errors;b.close()
 print(f'PASS: category tree, empty category, search, reorder payload and display, visibility, Add/Edit forms, bulk price payload, {n} responsive theme combinations (mock bridge)')
