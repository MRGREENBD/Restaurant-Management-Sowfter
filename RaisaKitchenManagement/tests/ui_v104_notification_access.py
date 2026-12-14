"""Browser-only regression: native permission state is supplied by mock bridge."""
from pathlib import Path
import ast
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
old=ast.parse(Path(__file__).with_name('ui_smoke.py').read_text())
mock=next(ast.literal_eval(x.value) for x in old.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
mock=mock.replace("role:'ADMIN',name:'admin'","role:window.testRole,name:'Tester',user:'u'")
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for role in ['ADMIN','MANAGER','CASHIER','WAITER','KITCHEN']:
  page=b.new_page(viewport={'width':390,'height':844});page.set_default_timeout(5000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content('<div id="app"></div><div id="toast"></div>');page.add_style_tag(content=(ROOT/'style.css').read_text());page.evaluate(mock)
  page.evaluate('''r=>{window.testRole=r;window.notificationGranted=false;Native.notificationsAllowed=()=>window.notificationGranted;}''',role)
  page.evaluate((ROOT/'app.js').read_text());page.locator('#username').fill('tester');page.locator('#password').fill('abc');page.locator('#login button').click();page.locator('nav').wait_for()
  header=page.locator('header [data-action=notificationPermission]');header.wait_for(state='visible')
  if role in ['ADMIN','MANAGER','CASHIER']:
   page.locator('#billRequestCount').click();page.locator('.bill-inbox [data-action=notificationPermission]').wait_for(state='visible')
  if role=='ADMIN':
   page.locator('nav [data-id=settings]').click();page.locator('#notificationSettings [data-action=notificationPermission]').wait_for(state='visible');page.locator('#notificationSettings [name=repeat]').select_option('60')
  page.evaluate('window.syncNotificationPermission()');assert header.is_visible()
  page.evaluate('window.notificationGranted=true;window.syncNotificationPermission()');assert page.locator('[data-action=notificationPermission]:visible').count()==0
  if role=='ADMIN':assert page.locator('#notificationSettings [name=repeat]').input_value()=='60'
  if role in ['ADMIN','MANAGER','CASHIER']:assert page.locator('#billRequestCount').is_visible()
  page.evaluate("window.notificationGranted=false;window.dispatchEvent(new Event('focus'))");assert header.is_visible()
  page.evaluate('window.notificationGranted=true;window.syncNotificationPermission()');assert page.locator('[data-action=notificationPermission]:visible').count()==0
  page.locator('header [data-action=lang]').click();page.wait_for_timeout(150);assert page.locator('[data-action=notificationPermission]:visible').count()==0
  assert not errors,errors;page.close()
 b.close()
print('PASS: all five roles, grant/deny/revoke, bill inbox and settings visibility, no form reset, rerender (mock bridge)')
