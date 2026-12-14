"""Run against a separately compiled desktop adapter containing the Android shared engine.
Argument: adapter source folder (raisa.jar, sqlite_worker.py, assets).
No physical Android or printer test."""
import sys,pathlib,tempfile,subprocess,urllib.request,json,uuid,sqlite3
base=pathlib.Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
 root=pathlib.Path(tmp); procs=[]
 def launch(name):
  d=root/name;d.mkdir();p=subprocess.Popen(['java','-Djava.awt.headless=true',f'-Draisa.sqlite.worker={base}/sqlite_worker.py',f'-Draisa.assets={base}/assets','-cp',str(base/'raisa.jar'),'com.raisakitchen.management.Desktop',str(d)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);procs.append(p);url=p.stdout.readline().strip();assert url.startswith('http://127.0.0.1:'),url;key=url.rstrip('/').split('/')[-1]
  def call(action,ok=True,**kwargs):
   q={'action':action,'op':str(uuid.uuid4()),**kwargs};req=urllib.request.Request(url+'api',data=json.dumps(q).encode(),headers={'Content-Type':'application/json','X-Raisa-Key':key});r=json.load(urllib.request.urlopen(req,timeout=25));assert bool(r.get('ok'))==ok,(q,r);return r
  return call
 try:
  h=launch('host');h('configure',mode='HOST');h('setup',username='admin',password='TestPassword123');h('login',username='admin',password='TestPassword123');assert not h('state')['deliveryChargeSettings']['enabled']
  assert h('state')['presentation']['historyLayout']=='B'
  for k in 'ABC':
   h('presentationSettings',paymentLayout='C',confirmationDesign='B',historyLayout=k,historyVisibility={'share':False,'refund':False})
   a=h('state')['presentation'];assert a['historyLayout']==k and a['historyVisibility']['share']==False and a['historyVisibility']['refund']==False and a['historyVisibility']['print']==True,a
  h('presentationSettings',ok=False,paymentLayout='C',confirmationDesign='B',historyLayout='Z')
  h('presentationSettings',paymentLayout='A',confirmationDesign='C');a=h('state')['presentation'];assert a['historyLayout']=='C' and not a['historyVisibility']['share']
  o=h('order',id=str(uuid.uuid4()),revision=0,type='PICKUP',currency='BDT',vatBps=0,phone='01712345678',items=[dict(line='l1',item='I1',portion='half',qty=2,price=15000,note='')])['order']
  h('pay',id=o['id'],revision=o['revision'],method='BKASH',amount=30000,reference='test',printReceipt=False)
  hist=h('orderHistory');row=next(x for x in hist['history'] if x['id']==o['id']);assert row['items'][0]['qty']==2 and row['payments'][0]['amount']==30000 and row['payments'][0]['method']=='BKASH' and row['paid']==30000 and row['revision']>0,row
  h('user',username='cashier',password='TestPassword123',role='CASHIER',name='Cashier');h('logout');h('login',username='cashier',password='TestPassword123');h('presentationSettings',ok=False,paymentLayout='B',confirmationDesign='B',historyLayout='A');assert h('state')['presentation']['historyLayout']=='C'
  conn=sqlite3.connect(root/'host'/'raisa.db');assert conn.execute('pragma integrity_check').fetchone()[0]=='ok'
  print('PASS: shared Java engine + real SQLite: default B, all history layouts, invalid layout rejected, prior-client save preserves history config, admin-only settings, paid history items/payment/revision and SQLite integrity.')
 finally:
  for p in procs:p.terminate()
  for p in procs:
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill();p.wait()
