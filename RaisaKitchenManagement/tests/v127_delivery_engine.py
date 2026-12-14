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
  def cfg(**kw):return h('deliveryChargeSettings',**({'enabled':True,'mode':'FIXED','fixed':6000,'allowWaiver':True,'freeEnabled':False,'threshold':150000}|kw))
  def req(**kw):return {'id':str(uuid.uuid4()),'revision':0,'type':'DELIVERY','currency':'BDT','vatBps':0,'phone':'01712345678','address':'Dhaka','items':[dict(line='l1',item='I1',portion='half',qty=2,price=15000,note='')]}|kw
  def order(**kw):return h('order',**req(**kw))['order']
  old=order();assert old['total']==30000 and old['deliveryCharge']==0
  cfg();fixed=order(expectedDeliveryCharge=6000);assert fixed['total']==36000 and fixed['deliveryCharge']==6000
  h('order',ok=False,**req(expectedDeliveryCharge=0));h('order',ok=False,**req());
  discounted=order(expectedDeliveryCharge=6000,discountBps=1000);assert discounted['total']==33000 and discounted['discount']==3000
  waived=order(expectedDeliveryCharge=0,deliveryWaive=True);assert waived['total']==30000
  pickup=order(type='PICKUP',expectedDeliveryCharge=6000);assert pickup['deliveryCharge']==0 and pickup['total']==30000
  cfg(freeEnabled=True,threshold=30000);free=order(expectedDeliveryCharge=0);assert free['deliveryCharge']==0
  cfg(mode='MANUAL');manual=order(expectedDeliveryCharge=7250,deliveryManual=7250);assert manual['total']==37250
  h('order',ok=False,**req(expectedDeliveryCharge=0,deliveryManual=0));h('order',ok=False,**req(expectedDeliveryCharge=0,deliveryManual=-1));
  h('user',username='cashier',password='TestPassword123',role='CASHIER',name='Cashier');h('logout');h('login',username='cashier',password='TestPassword123');h('deliveryChargeSettings',ok=False,enabled=False,mode='FIXED',fixed=0,allowWaiver=False,freeEnabled=False,threshold=1);h('order',ok=False,**req(expectedDeliveryCharge=0,deliveryWaive=True));assert order(expectedDeliveryCharge=6500,deliveryManual=6500)['total']==36500
  h('logout');h('login',username='admin',password='TestPassword123');cfg(enabled=False,fixed=20000);edited=h('order',**(fixed|{'expectedDeliveryCharge':6000}))['order'];assert edited['deliveryCharge']==6000 and edited['total']==36000
  assert order(expectedDeliveryCharge=0)['total']==30000
  h('pay',id=edited['id'],revision=edited['revision'],method='BKASH',amount=10000,reference='test',printReceipt=False);o=next(o for o in h('state')['orders'] if o['id']==edited['id']);assert o['paid']==10000
  h('pay',id=o['id'],revision=o['revision'],method='CARD',amount=26000,printReceipt=False);o=next(o for o in h('state')['orders'] if o['id']==edited['id']);assert o['paid']==36000 and o['status']=='PAID';assert o['deliveryCharge']==6000
  r=h('salesReport');assert r['total']['deliveryCharge']==6000 and r['total']['foodSales']==30000 and r['total']['sales']==36000,r['total'];assert r['days'][0]['deliveryCharge']==6000
  cfg();h('vat',vatBps=500);cod=order(vatBps=500,expectedDeliveryCharge=6000,discountBps=1000);assert cod['total']==34350 and cod['vat']==1350,cod
  h('kitchen',id=cod['id'],kitchen='READY');cod=next(o for o in h('state')['orders'] if o['id']==cod['id']);h('pay',id=cod['id'],revision=cod['revision'],method='CASH',amount=34350,tendered=35000,riderPayment=True,printReceipt=True);cod=next(o for o in h('state')['orders'] if o['id']==cod['id']);assert cod['fulfillment']=='DELIVERED' and cod['status']=='PAID' and cod['payments'][0]['change']==650
  conn=sqlite3.connect(root/'host'/'raisa.db');receipt=json.loads(conn.execute("select payload from print_jobs where order_id=? and role='RECEIPT'",(cod['id'],)).fetchone()[0]);assert receipt['order']['deliveryCharge']==6000 and receipt['order']['total']==34350
  assert conn.execute('pragma integrity_check').fetchone()[0]=='ok' 
  print('PASS: shared Java engine + real SQLite: disabled, fixed, stale/missing fee, food discount, waiver, pickup isolation, free threshold, manual validation, unauthorized staff, old fee preservation, mixed payment, settled delivery/food report, food VAT, COD cash and receipt payload, and integrity.')
 finally:
  for p in procs:p.terminate()
  for p in procs:
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill();p.wait()
