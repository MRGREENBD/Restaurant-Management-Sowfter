"""Catalog layout and settings regression using the existing mock native bridge."""
from pathlib import Path
import ast, re
def contrast(a,b):
 def lum(s):
  v=[int(x)/255 for x in re.findall(r"\d+",s)[:3]];v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v];return sum(x*y for x,y in zip(v,[.2126,.7152,.0722]))
 x,y=sorted([lum(a),lum(b)]);return (y+.05)/(x+.05)
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text()); mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("mode:'HOST'","mode:'HOST',lang:'en',theme:'emerald'").replace("role:'ADMIN',name:'admin'","role:'ADMIN',name:'admin',user:'u'")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); pg=b.new_page(viewport={'width':390,'height':844}); pg.set_default_timeout(6000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content('<div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate("db.categories.push({id:'C2',name:'Rice',parent:''});db.items.push({id:'I2',name:'Alfaham Mandi',category:'C2',currency:'BDT',available:true,quarter:15000,half:25000,full:45000});");pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.locator('nav').wait_for();pg.locator('[data-action=moreMenu]').click();pg.locator('#moreDialog [data-id=dining]').click();pg.locator('[data-action=tableOpen][data-id=T1]').click();pg.locator('.catalog-grid').wait_for();
 print('normal',pg.locator('.catalog-grid').evaluate("x=>({cols:getComputedStyle(x).gridTemplateColumns,width:x.clientWidth,heights:[...x.children].map(y=>y.offsetHeight)})"),flush=True)
 assert pg.locator('.catalog-grid').evaluate("x=>getComputedStyle(x).gridTemplateColumns.split(' ').length")==2
 assert pg.locator('.product-media').first.evaluate('x=>x.offsetHeight')==54
 assert pg.locator('.placeholder svg').nth(0).inner_html()!=pg.locator('.placeholder svg').nth(1).inner_html()
 pg.locator('#searchFood').fill('mandi');assert pg.locator('.quick-product').count()==1;pg.locator('#searchFood').fill('');assert pg.locator('.quick-product').count()==2
 pg.locator('[data-action=cat][data-id=C2]').click();assert pg.locator('.quick-product').count()==1;pg.locator('[data-action=cat][data-id=""]').click()
 pg.locator('[data-action=add][data-id=I1]').click();pg.locator('#quickProductDialog .variant-tile').first.click();pg.locator('#quickProductDialog .variant-tile').first.click();assert pg.evaluate('draft.items[0].qty')==2;pg.locator('#quickProductDialog [data-action=quickClose]').first.click()
 n=0
 for lang in ['en','bn']:
  pg.evaluate('(v)=>{lang=v;show()}',lang)
  for w in [320,390,720]:
   pg.set_viewport_size({'width':w,'height':844})
   for font in ['80','100','160']:
    pg.evaluate('(v)=>document.documentElement.dataset.font=v',font)
    for theme in ['light','dark','red','yellow','emerald','midnight','royal','burgundy','pearl','graphite']:
     pg.evaluate('(v)=>document.documentElement.dataset.theme=v',theme)
     assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(lang,w,font,theme)
     assert pg.locator('.quick-product').evaluate_all('xs=>xs.every(x=>x.scrollWidth<=x.clientWidth+2)'),(lang,w,font,theme)
     for fg,bg in pg.locator('.product-title h3,.product-price').evaluate_all("xs=>xs.map(x=>[getComputedStyle(x).color,getComputedStyle(x.closest('button')).backgroundColor])"):
      assert contrast(fg,bg)>=4.49,(theme,fg,bg)
     n+=1
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("lang='en';theme='emerald';document.documentElement.dataset.font='100';render()");pg.locator('.product-catalog').screenshot(path='/tmp/raisa122_catalog.png')
 pg.evaluate("productDensity='large';productImages=true;show()");assert pg.locator('.product-media').first.evaluate('x=>x.offsetHeight')==120
 pg.evaluate("productDensity='standard';show()");assert pg.locator('.product-media').first.evaluate('x=>x.offsetHeight')==84
 pg.evaluate("productImages=false;show()");assert pg.locator('.product-media').count()==0;assert pg.locator('.inline-food-icon').count()==2
 pg.evaluate("page='settings';render();document.querySelectorAll('#main details').forEach(x=>x.open=true)");pg.locator('[data-product-density]').select_option('compact');pg.wait_for_function("productDensity==='compact'");pg.locator('[data-product-images]').check();pg.wait_for_function('productImages===true');assert pg.evaluate("calls.some(c=>c.action==='localAppearance'&&c.density==='compact'&&c.images===true)")
 assert not errors,errors
 b.close()
 print(f'PASS: {n} catalog screen layouts; search, category, variant repeat, distinct icons, card density, image visibility and settings bridge.')
