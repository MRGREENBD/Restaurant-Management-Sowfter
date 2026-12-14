from pathlib import Path
import ast, time, os, threading, http.server
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
mock=next(ast.literal_eval(x.value) for x in ast.parse(Path(__file__).with_name('ui_smoke.py').read_text()).body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
cfg={k:k!='cashier' for k in ['enabled','cashier','ptt','ringtone','vibration','speaker','background','noise','echo','history','messages','quickMessages','readStatus']}
call=None; signals=[]; chats=[]; ready=set(); read=0; users=[dict(id='admin',name='Admin',role='ADMIN',busy=False),dict(id='rider',name='Rider 01',role='DRIVER',busy=False)]
def rpc(src, who, q):
 global call,signals,cfg,read
 op=q['opVoice']; outgoing=who=='admin'
 if op=='chatThread': return dict(ok=True,messages=chats,myId=who,lastSeq=len(chats),canMessage=True,more=False,read=read if outgoing else 0,delivered=read if outgoing else 0)
 if op=='chatSend':
  if not any(m['id']==q['id'] for m in chats): chats.append(dict(id=q['id'],text=q['text'],**{'from':who},time=1780000000000,seq=len(chats)+1))
  return dict(ok=True)
 if op=='chatRead':
  if not outgoing:read=max(read,q['seq'])
  return dict(ok=True)
 if op=='status':
  if q.get('pttListen'):ready.add(who)
  else:ready.discard(who)
 if op=='start': call=dict(id=q['id'],state='ACTIVE' if q['mode']=='PTT' else 'RINGING',reason='',mode=q['mode']);signals=[]
 elif op=='accept': call['state']='ACTIVE'
 elif op=='end': call['state']='ENDED'; call['reason']='ENDED'
 elif op=='signal': signals.append(dict(seq=len(signals)+1,fromCaller=outgoing,kind=q['kind'],payload=q['payload']))
 elif op=='settings': cfg=q['config']
 elif op=='floor': call['floor']=who if q['down'] else ''
 v=dict(call or {})
 if v:v.update(outgoing=outgoing,peer='Rider 01' if outgoing else 'Admin',peerRole='DRIVER' if outgoing else 'ADMIN',signals=[s for s in signals if s['fromCaller']!=outgoing and s['seq']>q.get('after',0)],talk='SELF' if v.get('floor')==who else 'OTHER' if v.get('floor') else '')
 return dict(ok=True,config=cfg,canCall=True,canPtt=outgoing,users=[dict(u,canCall=True,canPtt=outgoing,canMessage=True,pttReady=u['id'] in ready,online=True,unread=int(not outgoing and len(chats)>read)) for u in users if u['id']!=who],messages176=dict(unread=int(not outgoing and len(chats)>read)),call=v,history=[])
class Handler(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  self.send_response(200); self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(b'<meta name="viewport" content="width=device-width,initial-scale=1"><div id="app"></div><div id="toast"></div>')
 def log_message(self,*a): pass
http=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler); threading.Thread(target=http.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{http.server_port}/index.html'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--disable-features=WebRtcHideLocalIpsWithMdns','--autoplay-policy=no-user-gesture-required'])
 ctx=b.new_context(permissions=['microphone'],viewport={'width':390,'height':844});errs=[];pages=[]
 for who in ('admin','rider'):
  pg=ctx.new_page();pg.set_default_timeout(10000);pg.on('pageerror',lambda x:errs.append(str(x)));pg.expose_binding('voiceRpcMock',rpc)
  pg.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('''who=>{window.RTCPeerConnection=class {constructor(){this.connectionState='new';this.iceGatheringState='complete';this.localDescription=null}addTrack(){} getTransceivers(){return [{direction:'sendrecv'}]} async createOffer(){return {type:'offer',sdp:'mock'}}async createAnswer(){return {type:'answer',sdp:'mock'}}async setLocalDescription(x){this.localDescription=x;if(x.type==='answer'){this.connectionState='connected';this.onconnectionstatechange?.()}}async setRemoteDescription(x){if(x.type==='answer'){this.connectionState='connected';this.onconnectionstatechange?.()}}close(){this.connectionState='closed'}addEventListener(){}removeEventListener(){}};Object.defineProperty(navigator,'mediaDevices',{configurable:true,value:{getUserMedia:async()=>{window.micRequests176=(window.micRequests176||0)+1;let ac=new AudioContext(),osc=ac.createOscillator(),gain=ac.createGain(),d=ac.createMediaStreamDestination();gain.gain.value=.05;osc.connect(gain);gain.connect(d);osc.start();await ac.resume();window.syntheticAudio174=ac;return d.stream}}});const old=Native.call;Native.call=(id,raw)=>{let q=JSON.parse(raw);if(q.action==='voice174')voiceRpcMock(who,q).then(r=>window.receive(id,JSON.stringify(r)));else old(id,raw)};Native.voicePrepare174=()=>setTimeout(()=>window.voicePermission174(true),0);Native.voiceRelease174=()=>{};Native.voiceListen176=()=>{window.listenRoute176=true};Native.voiceRoute174=r=>setTimeout(()=>window.voiceRouteResult174(r),0);Native.voiceRoutes174=()=>JSON.stringify(['Speaker','Earpiece']);}''',who);pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.wait_for_function('!!device.mode');pg.evaluate('''who=>{session={user:who,name:who,role:who==='admin'?'ADMIN':'DRIVER'};lang='en';theme='emerald';state.online=true;voiceReset174();render();voiceTick174()}''',who);pages.append(pg)
 a,r=pages;a.wait_for_function('voice174.can&&voice174.users.length===1');r.wait_for_function('voice174.can&&voice174.users.length===1');a.evaluate('voiceOpen174()');r.evaluate('voiceOpen174()');assert not r.locator('[data-v174=pttStart]').count();r.locator('[data-v174=pttListen]').click();a.wait_for_function('voice174.users[0].pttReady');a.locator('[data-v174=pttStart]').click();r.wait_for_function('voice174.call?.state==="ACTIVE"');assert not r.locator('[data-v174=accept]').count();assert not r.locator('#v174-ptt').count();assert not r.evaluate('window.micRequests176||0');r.wait_for_function('window.listenRoute176===true');a.wait_for_function('voice174.peer?.connectionState==="connected"',timeout=23000);r.wait_for_function('voice174.peer?.connectionState==="connected"');assert a.evaluate('voice174.stream.getAudioTracks().every(t=>!t.enabled)');a.locator('#v174-ptt').hover();a.mouse.down();a.wait_for_function('voice174.stream.getAudioTracks().some(t=>t.enabled)');a.mouse.up();a.wait_for_function('voice174.stream.getAudioTracks().every(t=>!t.enabled)');r.screenshot(path=os.getenv('RAISA_SCREEN_DIR','/tmp')+'/ptt-listener.png');r.locator('[data-v174=end]').click();a.wait_for_function('voice174.call===null');assert not a.evaluate('!!voice174.stream') and not r.evaluate('!!voice174.stream');assert not a.locator('[data-v174=back]').count() and not r.locator('[data-v174=back]').count();a.locator('[data-v174=chat]').click();a.locator('#chatComposer176').fill('বাংলা test <script>alert(1)</script>');a.locator('[data-v174=chatSend]').click();a.wait_for_function('chat176.rows.length===1');assert len(chats)==1;r.locator('[data-v174=chat]').click();r.wait_for_function('chat176.rows.length===1');assert r.locator('.chat-bubble176').inner_text().find('<script>')>=0;assert r.locator('.chat-bubble176 script').count()==0;a.wait_for_function('chat176.read===1');
 for pg in pages:
  for width in [320,360,390,768,1280]:
   pg.set_viewport_size({'width':width,'height':844});assert pg.locator('.v174-panel').evaluate('n=>n.scrollWidth<=n.clientWidth+1'),width
 r.set_viewport_size({'width':390,'height':844});r.screenshot(path=os.getenv('RAISA_SCREEN_DIR','/tmp')+'/chat-preview.png');assert not errs,errs;b.close()
print('PASS Chromium UI with mocked media and server: staff messaging, escaped text, read receipt, opt-in direct intercom, receiver microphone unused, floor release, hangup, 10 viewport checks')
