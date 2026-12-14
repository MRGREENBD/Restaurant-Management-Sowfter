"""Execute source schema and exact kitchen queue query in real desktop SQLite.
Not an Android Engine integration test."""
import sqlite3, json, re
from pathlib import Path
j=Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management'
schema=(j/'Store.java').read_text().split('SCHEMA={',1)[1].split('};',1)[0]
d=sqlite3.connect(':memory:');d.execute('PRAGMA foreign_keys=ON')
for v in re.findall(r'"(?:[^"\\]|\\.)*"',schema):d.execute(json.loads(v))
d.execute("INSERT INTO users VALUES('u','admin','ADMIN','salt','hash')")
for id,table in [('o','T1'),('other','T2')]:d.execute('INSERT INTO orders VALUES(?,?,1,\'ACTIVE\',?,\'{}\',0)',(id,'u',table))
d.commit()
try:
 d.execute("UPDATE orders SET table_id='T2',revision=2 WHERE id='o'");raise AssertionError('Occupied table accepted')
except sqlite3.IntegrityError:d.rollback()
assert d.execute("SELECT table_id,revision FROM orders WHERE id='o'").fetchone()==('T1',1)
d.execute('BEGIN');d.execute("UPDATE orders SET table_id=NULL,revision=2,data=? WHERE id='o'",(json.dumps({'type':'PICKUP','queue':'022'}),));d.execute("INSERT INTO operations VALUES('transfer1','u','{}')");d.commit()
assert d.execute("SELECT table_id,revision FROM orders WHERE id='o'").fetchone()==(None,2)
d.execute("INSERT INTO orders VALUES('new','u',1,'ACTIVE','T1','{}',0)");d.commit()
try:
 d.execute('BEGIN');d.execute("UPDATE orders SET table_id='T3',revision=3 WHERE id='o'");d.execute("INSERT INTO operations VALUES('transfer1','u','{}')");d.commit();raise AssertionError('Duplicate op accepted')
except sqlite3.IntegrityError:d.rollback()
assert d.execute("SELECT table_id,revision FROM orders WHERE id='o'").fetchone()==(None,2)
# Same-order KOT FIFO must not let a modification overtake an earlier retry.
for id,oid,when,next_try in [('old','o',100,500),('pair','o',100,0),('unrelated','other',101,0)]:d.execute("INSERT INTO print_jobs(id,order_id,role,state,payload,created,next_try) VALUES(?,?,'KITCHEN','PENDING','{}',?,?)",(id,oid,when,next_try))
query=re.search(r'"(SELECT p\.id,p\.payload,p\.attempts FROM print_jobs p .*? LIMIT 1)"',(j/'Printer.java').read_text()).group(1)
assert d.execute(query,('KITCHEN',200,0,0)).fetchone()[0]=='unrelated'
d.execute("UPDATE print_jobs SET state='SENT_UNCONFIRMED' WHERE id='unrelated'")
assert d.execute(query,('KITCHEN',200,0,0)).fetchone() is None
assert d.execute(query,('KITCHEN',600,0,0)).fetchone()[0]=='old'
d.execute("UPDATE print_jobs SET state='SENT_UNCONFIRMED' WHERE id='old'")
assert d.execute(query,('KITCHEN',600,0,0)).fetchone()[0]=='pair'
assert d.execute('PRAGMA quick_check').fetchone()[0]=='ok'
print('PASS: SQLite table uniqueness, atomic table release, same-operation rollback, per-order kitchen FIFO and integrity; exact schema/query, not Android Engine.')
