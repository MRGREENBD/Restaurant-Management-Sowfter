from pathlib import Path
import sqlite3,re
root=Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management'
s=(root/'PrintHistory.java').read_text(); method=s.split('static JSONObject cancelAll160',1)[1].split('static String change',1)[0];sql=re.search(r'compileStatement\("([^"]+)"\)',method).group(1)
d=sqlite3.connect(':memory:');d.executescript('CREATE TABLE print_jobs(id INTEGER PRIMARY KEY,state TEXT,error TEXT);CREATE TABLE orders(id INTEGER,paid INTEGER);INSERT INTO orders VALUES(1,500);')
for st,n in [('PENDING',101),('FAILED',3),('NEEDS_REVIEW',2),('SENDING',1),('SENT_UNCONFIRMED',1),('CANCELLED',1),('EXPIRED',1)]:d.executemany('INSERT INTO print_jobs(state,error) VALUES(?,?)',[(st,None)]*n)
assert d.execute(sql,(' | Bulk cancelled by admin',)).rowcount==106
assert d.execute(sql,(' | Bulk cancelled by admin',)).rowcount==0
assert dict(d.execute('SELECT state,count(*) FROM print_jobs GROUP BY state'))=={'CANCELLED':107,'EXPIRED':1,'SENDING':1,'SENT_UNCONFIRMED':1}
assert d.execute('SELECT paid FROM orders').fetchone()==(500,)
assert d.execute("SELECT count(*) FROM print_jobs WHERE error LIKE '%Bulk cancelled%' ").fetchone()==(106,)
assert 'Access.require(d,s,"HISTORY")' in method and 'q.optBoolean("confirmed")' in method and '"ADMIN","MANAGER"' in method
assert 'case "printCancelAll160": {result=PrintHistory.cancelAll160' in (root/'Engine.java').read_text()
print('PASS: actual bulk SQL >100 jobs, repeat idempotence, SENDING/history/payment preservation; role and confirmation guards source-checked')
