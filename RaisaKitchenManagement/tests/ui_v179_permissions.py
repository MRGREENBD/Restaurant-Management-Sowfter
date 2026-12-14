"""Call dismissal and advanced permission form against the actual UI, mocked bridge."""
from pathlib import Path
import ast,os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app/src/main/assets'
mock=next(ast.literal_eval(x.value) for x in ast.parse(Path(__file__).with_name('ui_smoke.py').read_text()).body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(root/'style.css').read_text());pg.evaluate(mock);pg.evaluate('window.setInterval=()=>0;Native.voiceRelease174=()=>{window.releases179=(window.releases179||0)+1};Native.voiceRing177=()=>{};Native.notificationsAllowed=()=>true');pg.add_script_tag(content=(root/'app.js').read_text());pg.wait_for_function('!!device.mode');pg.evaluate("session={user:'admin',name:'Admin',role:'ADMIN'};state.online=true;lang='en';theme='emerald';page='dining';voiceReset174();render();window.status179={config:{enabled:true},canCall:true,users:[],permissions179:{connect:true}}")
 # Real UI permission editor with persisted legacy/advanced flags and hard ceiling.
 pg.evaluate("document.querySelector('#main').innerHTML=permissionEditor({id:'r',username:'del',role:'DRIVER',permissions:{DELIVERY:true},communication179:{receiveCall:false,voiceNote:false}})")
 f=pg.locator('#permissionForm');assert f.count()==1
 for k in ['sendPtt','remoteSpeaker']:assert f.locator('[name=comm179_'+k+']').is_disabled() and not f.locator('[name=comm179_'+k+']').is_checked()
 for k in ['receiveCall','voiceNote']:assert not f.locator('[name=comm179_'+k+']').is_checked()
 assert f.locator('[name=DELIVERY]').is_checked();assert f.locator('[name=PAY]').is_disabled()
 for width in [320,390,768,1280]:
  pg.set_viewport_size({'width':width,'height':844});assert f.evaluate('n=>n.scrollWidth<=n.clientWidth+1'),width
 pg.set_viewport_size({'width':390,'height':844});f.locator('fieldset').first.screenshot(path=os.environ.get('RAISA_SCREEN_DIR','/tmp')+'/advanced-permissions.png')
 # capture actual form payload, not backend; backend separately tested in Java.
 pg.evaluate("mutate=async(a,q)=>{window.saved179={a,q}};refresh=async()=>{};show=()=>{}")
 f.locator('[name=comm179_receiveCall]').check();pg.evaluate("formSubmit(document.getElementById('permissionForm'))")
 q=pg.evaluate('saved179.q');assert q['communication179']['receiveCall'] and not q['communication179']['voiceNote'] and q['permissions']['DELIVERY']
 pg.evaluate("render();voiceReset174();window.call179={id:'ring-179-000000000001',state:'RINGING',mode:'VOICE',peer:'del',peerRole:'DRIVER',outgoing:false}")
 # Incoming overlay on POS; remote end must clear it and ignore repeated end response.
 pg.evaluate('voiceApply174({...status179,call:call179})');assert pg.locator('.v174-panel').count()==1
 pg.evaluate("voiceApply174({...status179,call:{...call179,state:'ENDED',reason:'DECLINED'}})");assert pg.locator('.v174-panel').count()==0;assert pg.evaluate('voice174.call===null')
 pg.evaluate('voiceApply174({...status179,call:call179})');assert pg.locator('.v174-panel').count()==0
 # Previous Connect page preserved; no terminal call dialog; no-call response also cleans.
 pg.evaluate("voice174.open=true;voice174.view='users';voiceDraw174();call179.id='ring-179-000000000002';voiceApply174({...status179,call:call179})")
 pg.evaluate('voiceApply174({...status179,call:{}})');assert pg.locator('.v174-panel').count()==1;assert pg.evaluate('voice174.call===null&&voice174.view==="users"');assert not pg.locator('[data-v174=back]').count()
 # Revocation removes active communication surface and audio without closing unrelated page.
 pg.evaluate("call179.id='ring-179-000000000003';voiceApply174({...status179,call:call179});voiceApply174({...status179,permissions179:{connect:false},call:{...call179,state:'ENDED'}})");assert pg.locator('.v174-panel').count()==0;assert pg.evaluate('voice174.call===null&&!voice174.pttListen&&!voice174.open');assert not errors,errors
 b.close()
print('PASS advanced permission form, role ceiling, saved payload, 4 widths, incoming dismissal, stale replay, previous Connect restoration, revoked communication cleanup')
