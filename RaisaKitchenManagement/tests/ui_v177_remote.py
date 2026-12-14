from pathlib import Path
import ast, time, os, threading, http.server
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets'
mock=next(ast.literal_eval(x.value) for x in ast.parse(Path(__file__).with_name('ui_smoke.py').read_text()).body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='MOCK' for t in x.targets))
cfg={k:k!='cashier' for k in ['enabled','cashier','ptt','ringtone','vibration','speaker','background','noise','echo','history']}
call=None; signals=[]; users=[dict(id='admin',name='Admin',role='ADMIN',busy=False),dict(id='rider',name='Rider 01',role='DRIVER',busy=False)]
def rpc(src, who, q):
 global call,signals,cfg
 op=q['opVoice']; outgoing=who=='admin'
 if op=='start': call=dict(id=q['id'],state='RINGING',reason='',mode=q['mode']);signals=[]
 elif op=='accept': call['state']='ACTIVE'
 elif op=='end': call['state']='ENDED'; call['reason']='ENDED'
 elif op=='signal': signals.append(dict(seq=len(signals)+1,fromCaller=outgoing,kind=q['kind'],payload=q['payload']))
 elif op=='settings': cfg=q['config']
 elif op=='routeConsent':call['allow_'+who]=q['allow']
 elif op=='remoteSpeaker':
  peer='rider' if outgoing else 'admin'
  assert call.get('allow_'+peer) and outgoing
  call['seq_'+peer]=call.get('seq_'+peer,0)+1;call['speaker_'+peer]=q['speaker']
 elif op=='routeAck':call['ack_'+who]=q['seq'];call['actual_'+who]=q['actual']
 elif op=='chatPermission':return dict(ok=True)
 elif op=='floor': call['floor']=who if q['down'] else ''
 v=dict(call or {})
 if v:v.update(remoteAllowed=v.get('allow_'+('rider' if outgoing else 'admin'),False),routeSeq=v.get('seq_'+who,0),routeAck=v.get('ack_'+who,0),routeSpeaker=v.get('speaker_'+who,False),peerRouteSeq=v.get('seq_'+('rider' if outgoing else 'admin'),0),peerRouteAck=v.get('ack_'+('rider' if outgoing else 'admin'),0),peerRouteActual=v.get('actual_'+('rider' if outgoing else 'admin'),''),outgoing=outgoing,peer='Rider 01' if outgoing else 'Admin',peerRole='DRIVER' if outgoing else 'ADMIN',signals=[s for s in signals if s['fromCaller']!=outgoing and s['seq']>q.get('after',0)],talk='SELF' if v.get('floor')==who else 'OTHER' if v.get('floor') else '')
 return dict(ok=True,config=cfg,canCall=outgoing,users=[u for u in users if u['id']!=who] if outgoing else [],call=v,history=[])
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
  pg.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><div id="app"></div><div id="toast"></div>');pg.add_style_tag(content=(ROOT/'style.css').read_text());pg.evaluate(mock);pg.evaluate('''who=>{window.RTCPeerConnection=class {constructor(){this.connectionState='new';this.iceGatheringState='complete';this.localDescription=null}addTrack(){} async createOffer(){return {type:'offer',sdp:'mock'}}async createAnswer(){return {type:'answer',sdp:'mock'}}async setLocalDescription(x){this.localDescription=x;if(x.type==='answer'){this.connectionState='connected';this.onconnectionstatechange?.()}}async setRemoteDescription(x){if(x.type==='answer'){this.connectionState='connected';this.onconnectionstatechange?.()}}close(){this.connectionState='closed'}addEventListener(){}removeEventListener(){}};Object.defineProperty(navigator,'mediaDevices',{configurable:true,value:{getUserMedia:async()=>{let ac=new AudioContext(),osc=ac.createOscillator(),gain=ac.createGain(),d=ac.createMediaStreamDestination();gain.gain.value=.05;osc.connect(gain);gain.connect(d);osc.start();await ac.resume();window.syntheticAudio174=ac;return d.stream}}});const old=Native.call;Native.call=(id,raw)=>{let q=JSON.parse(raw);if(q.action==='voice174')voiceRpcMock(who,q).then(r=>window.receive(id,JSON.stringify(r)));else old(id,raw)};Native.voicePrepare174=()=>setTimeout(()=>window.voicePermission174(true),0);Native.voiceRelease174=()=>{};Native.voiceRoute174=r=>setTimeout(()=>window.voiceRouteResult174(r),0);Native.voiceRoutes174=()=>JSON.stringify(['Speaker','Earpiece']);Native.voiceRing177=(id,kind)=>{window.ring177Last=kind;};Native.voiceRouteRemote177=(route,id,seq)=>setTimeout(()=>window.voiceRemoteRouteResult177(id,seq,route),0);}''',who);pg.add_script_tag(content=(ROOT/'app.js').read_text());pg.wait_for_function('!!device.mode');pg.evaluate('''who=>{session={user:who,name:who,role:who==='admin'?'ADMIN':'DRIVER'};lang='en';theme='emerald';state.online=true;voiceReset174();render();voiceTick174()}''',who);pages.append(pg)
 a,r=pages;a.wait_for_function('voice174.can&&voice174.users.length===1');a.evaluate('voiceOpen174()');a.locator('[data-v174=chatPermission]').click();assert a.locator('.v177-permission').is_visible();a.locator('#v177-call').uncheck();a.wait_for_timeout(2300);assert not a.locator('#v177-call').is_checked();a.locator('[data-v174=permissionCancel]').click();assert not a.locator('.v177-permission').count();a.locator('[data-v174=chatPermission]').click();a.screenshot(path=os.getenv('RAISA_SCREEN_DIR','/tmp')+'/permission-preview.png');a.locator('[data-v174=permissionSave]').click();a.locator('[data-v174=start]').click();r.wait_for_function('voice174.call?.state==="RINGING"');assert not r.evaluate('!!voice174.stream');assert r.evaluate('window.ring177Last')=='in';assert a.evaluate('window.ring177Last')=='out';r.locator('[data-v174=accept]').click();
 try:
  for pg in pages:pg.wait_for_function('voice174.peer?.connectionState==="connected"',timeout=23000)
 except Exception:
  for pg in pages: print(pg.evaluate('({call:voice174.call?.state,error:voice174.error,local:voice174.localId,peer:voice174.peer?.connectionState,ice:voice174.peer?.iceConnectionState,stream:!!voice174.stream,after:voice174.after,role:session?.role})'))
  print('signals',[(s['kind'],len(s['payload']),s['payload'][:350]) for s in signals], 'errors',errs,flush=True)
  raise
 assert a.evaluate('voice174.route')=='Earpiece' and r.evaluate('voice174.route')=='Earpiece';assert a.evaluate('window.ring177Last')=='' and r.evaluate('window.ring177Last')==''
 assert a.locator('[data-v174=remoteOn]').is_disabled();assert not r.locator('[data-v174=remoteOn]').count();r.locator('[data-v174=remoteConsent]').click();a.wait_for_function('voice174.call.remoteAllowed');a.locator('[data-v174=remoteOn]').click();r.wait_for_function('voice174.route==="Speaker"');a.wait_for_function('voice174.call.peerRouteActual==="Speaker"');a.locator('[data-v174=remoteOff]').click();r.wait_for_function('voice174.route==="Earpiece"');a.wait_for_function('voice174.call.peerRouteActual==="Earpiece"');r.locator('[data-v174=speaker]').click();a.wait_for_function('!voice174.call.remoteAllowed');assert r.evaluate('voice174.route')=='Speaker';assert a.locator('[data-v174=remoteOn]').is_disabled();
 for width in [320,360,390,768,1280]:
  a.set_viewport_size({'width':width,'height':844});assert a.locator('.v174-panel').evaluate('n=>n.scrollWidth<=n.clientWidth+1'),width
 a.set_viewport_size({'width':390,'height':844});a.screenshot(path=os.getenv('RAISA_SCREEN_DIR','/mnt/data/work174')+'/voice-active.png');a.locator('[data-v174=mute]').click();assert a.evaluate('voice174.stream.getAudioTracks().every(t=>!t.enabled)');a.locator('[data-v174=mute]').click();assert a.evaluate('voice174.stream.getAudioTracks().every(t=>t.enabled)');a.locator('[data-v174=min]').click();assert a.locator('.v174-mini').is_visible();a.locator('[data-v174=expand]').click();r.locator('[data-v174=end]').click();a.wait_for_function('voice174.call===null');assert not a.evaluate('!!voice174.stream') and not r.evaluate('!!voice174.stream');assert not a.locator('[data-v174=back]').count() and not r.locator('[data-v174=back]').count();assert not r.locator('.v174-panel').count();a.locator('[data-v174=start]').click();r.wait_for_function('voice174.call?.state==="RINGING"');r.screenshot(path=os.getenv('RAISA_SCREEN_DIR','/mnt/data/work174')+'/voice-incoming.png');r.locator('[data-v174=end]').click();a.wait_for_function('voice174.call===null');assert not errs,errs;b.close()
print('PASS mock: native ring bridge start/stop, themed permission popup and draft retention, Earpiece default, consent gated Remote ON/OFF with acknowledgment, recipient override, ordinary staff restriction, mute, minimize, end, decline, 5 widths')
