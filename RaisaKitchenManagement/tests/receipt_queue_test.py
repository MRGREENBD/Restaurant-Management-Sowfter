"""Desktop SQLite model using source schema and queue SQL. Not Android Engine execution."""
import sqlite3,json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management'
source=(root/'Store.java').read_text();engine=(root/'Engine.java').read_text();rules=(root/'ReceiptRules.java').read_text();printer=(root/'Printer.java').read_text()
db=sqlite3.connect(':memory:');db.execute('PRAGMA foreign_keys=ON')
for sql in re.findall(r'"(?:[^"\\]|\\.)*"',source.split('SCHEMA={',1)[1].split('};',1)[0]):db.execute(json.loads(sql))
# use actual table column layouts, only synthetic non-personal orders
cols={r[1] for r in db.execute('pragma table_info(users)')}
u={'id':'u','username':'cashier','role':'CASHIER','salt':'s','hash':'h'}
db.execute('insert into users('+','.join(k for k in u if k in cols)+') values('+','.join('?' for k in u if k in cols)+')',tuple(v for k,v in u.items() if k in cols))
query=re.search(r'"(SELECT id,payload FROM print_jobs WHERE order_id=\? AND role=\'RECEIPT\' AND state IN \([^"\n]+\))"',rules).group(1)
where="id=? AND state IN ('PENDING','FAILED','NEEDS_REVIEW')";assert where in rules
for i,typ in enumerate(['DINE_IN','PICKUP','DELIVERY']):
 oid='o'+str(i);o={'id':oid,'owner':'u','type':typ,'status':'ACTIVE','revision':1,'total':85050};db.execute('insert into orders(id,owner,revision,status,table_id,data,updated) values(?,?,?,?,?,?,?)',(oid,'u',1,'ACTIVE',None,json.dumps(o),1))
 for suffix,role,title,state in [('k','KITCHEN','NEW ORDER','PENDING'),('u','RECEIPT','UNPAID BILL','PENDING'),('a','RECEIPT','UNPAID BILL','SENT_UNCONFIRMED'),('f','RECEIPT','UNPAID BILL','FAILED'),('r','RECEIPT','REFUND RECORD','PENDING')]:
  db.execute('insert into print_jobs(id,order_id,role,state,payload,created) values(?,?,?,?,?,?)',(oid+suffix,oid,role,state,json.dumps({'order':o,'title':title}),1))
 db.commit()
 with db:
  # Settlement and its receipt choice live inside a single transaction in Engine.
  for id,payload in db.execute(query,(oid,)).fetchall():
   if json.loads(payload)['title'].startswith('UNPAID BILL'): db.execute('UPDATE print_jobs SET state="SUPERSEDED" WHERE '+where,(id,))
  o.update(status='PAID',revision=2,receiptMode='PRINT' if i==1 else 'PAPERLESS');db.execute('update orders set status=?,revision=?,data=? where id=? and revision=1',('PAID',2,json.dumps(o),oid))
  if i==1:db.execute('insert into print_jobs(id,order_id,role,state,payload,created) values(?,?,?,?,?,?)',(oid+'p',oid,'RECEIPT','PENDING',json.dumps({'order':o,'title':'PAID RECEIPT'}),2))
  db.execute('insert into operations(id,actor,result) values(?,?,?)',('op'+oid,'u','{}'))
 assert db.execute('select state from print_jobs where id=?',(oid+'k',)).fetchone()[0]=='PENDING'
 assert db.execute('select state from print_jobs where id=?',(oid+'u',)).fetchone()[0]=='SUPERSEDED'
 assert db.execute('select state from print_jobs where id=?',(oid+'f',)).fetchone()[0]=='SUPERSEDED'
 assert db.execute('select state from print_jobs where id=?',(oid+'a',)).fetchone()[0]=='SENT_UNCONFIRMED'
 assert db.execute('select state from print_jobs where id=?',(oid+'r',)).fetchone()[0]=='PENDING'
 assert db.execute('select count(*) from print_jobs where id=?',(oid+'p',)).fetchone()[0]==int(i==1)
 assert db.execute('update orders set revision=3 where id=? and revision=1',(oid,)).rowcount==0
 try:db.execute('insert into operations(id,actor,result) values(?,?,?)',('op'+oid,'u','{}'));raise AssertionError('duplicate accepted')
 except sqlite3.IntegrityError: pass
assert 'if(print)receiptJob(d,o,true,false)' in engine and 'q.optBoolean("printReceipt",false)' in engine
assert 'if(!force||Arrays.asList("PENDING","SENDING").contains(st))return' in engine
assert 'if(!o.optBoolean("billRequested")||o.optString("billEventId").isEmpty())' in engine
assert "id=? AND state IN ('PENDING','SENDING')" in printer
assert db.execute('pragma quick_check').fetchone()[0]=='ok'
print('PASS: source queue SQL + SQLite transaction model: all services, print/no print, stale bill cancellation, unchanged KOT/refund, duplicate operation and stale revision rejection')
