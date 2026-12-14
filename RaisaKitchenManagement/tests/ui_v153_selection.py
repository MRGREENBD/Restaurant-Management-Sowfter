from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
a=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text());mock=next(ast.literal_eval(x.value) for x in a.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);pg.set_default_timeout(6000);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content('<meta name="viewport" content="width=device-width, initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.add_script_tag(content=(root/'app.js').read_text());pg.locator('#username').fill('admin');pg.locator('#password').fill('password');pg.locator('#login button').click();pg.wait_for_function('session&&!busy');
 pg.evaluate('''()=>{let el=document.createElement('section');el.id='selectionProbe';el.innerHTML='<strong>Ordinary text for long press</strong><p class="about-number">01816738876</p><input value="abcdef"><textarea>sample notes</textarea>';document.body.append(el)}''')
 for sel in ['#selectionProbe strong','#selectionProbe p']:
  loc=pg.locator(sel);assert loc.evaluate('e=>getComputedStyle(e).userSelect')=='none';assert not loc.evaluate("e=>e.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true}))");loc.evaluate("e=>{let r=document.createRange();r.selectNodeContents(e);let s=getSelection();s.removeAllRanges();s.addRange(r)}");pg.wait_for_function('getSelection().isCollapsed');
 for sel in ['#selectionProbe input','#selectionProbe textarea']:
  loc=pg.locator(sel);loc.fill('hello');loc.evaluate("e=>{e.focus();e.dispatchEvent(new PointerEvent('pointerdown',{pointerType:'touch',bubbles:true}));e.setSelectionRange(0,3);e.dispatchEvent(new Event('select',{bubbles:true}))}");assert loc.evaluate('e=>e.selectionStart===e.selectionEnd');assert not loc.evaluate("e=>e.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true}))");loc.press('End');loc.press('x');assert loc.input_value()=='hellox';
 assert not errors,errors;print('PASS: normal/explicitly selectable labels, context menu blocked, touch input selection collapsed, keyboard typing preserved (Chromium mock Native)');b.close()
