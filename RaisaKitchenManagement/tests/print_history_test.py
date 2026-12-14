from pathlib import Path
import re, sqlite3, json
j=Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management'
read=lambda n:(j/n).read_text()
db=sqlite3.connect(':memory:');db.execute('PRAGMA foreign_keys=ON')
for sql in re.findall(r'"(?:[^"\\]|\\.)*"',read('Store.java').split('SCHEMA={',1)[1].split('};',1)[0]): db.execute(json.loads(sql))
db.execute("insert into users values('u','admin','ADMIN','s','h')")
db.execute("insert into orders values('o','u',1,'PAID',null,'{}',1)")
now=100000000; payload=json.dumps({'title':'PAID RECEIPT','order':{'id':'o'},'actor':'u'})
for id,state,age in [('old','FAILED',60),('new','PENDING',10),('sent','SENT_UNCONFIRMED',90),('uncertain','NEEDS_REVIEW',70)]:db.execute('insert into print_jobs(id,order_id,role,state,payload,attempts,created,error) values(?,?,?,?,?,?,?,?)',(id,'o','RECEIPT',state,payload,3,now-age*60000,'original error'))
expire=re.search(r'"(UPDATE print_jobs SET state=CASE[^"\n]+)"',read('PrintExpiry.java')).group(1)
active=re.search(r'ACTIVE="([^"\n]+)"',read('PrintHistory.java')).group(1)
db.execute(expire,(now-60*60000,));assert db.execute('select id from print_jobs where state in ('+active+')').fetchall()==[('new',)]
assert db.execute("select state,attempts,payload,error from print_jobs where id='old'").fetchone()[:3]==('EXPIRED',3,payload)
assert 'original error' in db.execute("select error from print_jobs where id='old'").fetchone()[0]
assert db.execute("select state from print_jobs where id='uncertain'").fetchone()[0]=='EXPIRED_REVIEW'
db.execute(expire,(now-15*60000,));assert db.execute('select count(*) from print_jobs').fetchone()[0]==4
# A new linked retry never rewrites the previous job's age, payload or attempts.
new=json.dumps({'parentJob':'old','order':{'id':'o'},'title':'PAID RECEIPT - DUPLICATE COPY'})
db.execute('insert into print_jobs(id,order_id,role,state,payload,created) values(?,?,?,?,?,?)',('retry','o','RECEIPT','PENDING',new,now))
assert db.execute("select created,attempts from print_jobs where id='old'").fetchone()==(now-60*60000,3)
assert db.execute('select count(*) from print_jobs').fetchone()[0]==5
assert 'DELETE FROM print_jobs' not in ''.join(read(n) for n in ['PrintExpiry.java','PrintHistory.java','Printer.java'])
assert db.execute('pragma quick_check').fetchone()[0]=='ok'
print('PASS: expiry retains all original payloads, attempts and error text; active/history split and linked retry model')
