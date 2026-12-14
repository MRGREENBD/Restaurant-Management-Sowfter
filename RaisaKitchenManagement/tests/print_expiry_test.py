"""Actual Java SQL statements against desktop SQLite, not Android runtime."""
import json,re,sqlite3
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management'
def read(name): return (root/name).read_text()
def query(name,pattern): return re.search(pattern,read(name)).group(1)
db=sqlite3.connect(':memory:');db.execute('pragma foreign_keys=on')
for sql in re.findall(r'"(?:[^"\\]|\\.)*"',read('Store.java').split('SCHEMA={',1)[1].split('};',1)[0]):db.execute(json.loads(sql))
db.execute("insert into users(id,username,role,salt,hash) values('u','test','ADMIN','s','h')")
db.execute("insert into orders(id,owner,revision,status,data,updated) values('o','u',1,'PAID','{}',1)")
now=10_000_000; cutoff=now-3_600_000
expire=query('PrintExpiry.java',r'"(UPDATE print_jobs SET state=CASE[^"\n]+)"')
select=query('Printer.java',r'"(SELECT p.id,p.payload,p.attempts FROM print_jobs p[^"\n]+)"')
listing=query('PrintHistory.java',r'SELECT="([^"\n]+)"')+" WHERE state IN ("+query('PrintHistory.java',r'ACTIVE="([^"\n]+)"')+")"
claim=query('Printer.java',r'"(id=\? AND state=\'PENDING\' AND created>\?)"')

for role in ('KITCHEN','RECEIPT'):
 for state in ('PENDING','FAILED','NEEDS_REVIEW','SENDING','SENT_UNCONFIRMED','SUPERSEDED'):
  for offset in (-1,0,1):
   key=f'{role}-{state}-{offset}';db.execute('insert into print_jobs(id,order_id,role,state,payload,created) values(?,?,?,?,?,?)',(key,'o',role,state,'{}',cutoff+offset))
# Deadline check works even before cleanup and after a long connection/render.
assert db.execute(select,('KITCHEN',now,cutoff,cutoff)).fetchone()[0]=='KITCHEN-PENDING-1'
assert db.execute('update print_jobs set state="SENDING" where '+claim,('KITCHEN-PENDING-0',cutoff)).rowcount==0

# No configured printer required to run cleanup. At 60 minutes exactly, expire.
db.execute(expire,(cutoff,));db.execute(expire,(cutoff,))
for role in ('KITCHEN','RECEIPT'):
 for state in ('PENDING','FAILED','NEEDS_REVIEW','SENDING','SENT_UNCONFIRMED','SUPERSEDED'):
  for offset in (-1,0,1):
   expected=('EXPIRED_REVIEW' if state=='NEEDS_REVIEW' else 'EXPIRED') if offset<=0 and state in ('PENDING','FAILED','NEEDS_REVIEW') else state
   assert db.execute('select state from print_jobs where id=?',(f'{role}-{state}-{offset}',)).fetchone()[0]==expected
assert not any(row[2].startswith('EXPIRED') for row in db.execute(listing))
assert db.execute('select status from orders').fetchone()[0]=='PAID'
assert db.execute('pragma quick_check').fetchone()[0]=='ok'
# Restart recovery: interrupted sending becomes review then expires before worker starts.
recover=query('Store.java',r'"(UPDATE print_jobs SET state=\'NEEDS_REVIEW\'[^"\n]+)"')
db.execute(recover);db.execute(expire,(cutoff,));assert db.execute('select state from print_jobs where id="RECEIPT-SENDING-0"').fetchone()[0]=='EXPIRED_REVIEW'
assert 'EXPIRED_REVIEW' in read('ReceiptRules.java')
assert 'PrintExpiry.expire(d,J.now());for(String role' in read('Printer.java')
print('PASS: 60-minute boundary, both printer roles, offline restart, late claim/retry blocked, terminal jobs retained, orders intact')
