"""Desktop SQLite schema, occupied lifecycle and transactional daily sequence storage."""
import sqlite3,pathlib,re,json
p=pathlib.Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management/Store.java'
chunk=p.read_text().split('SCHEMA={',1)[1].split('};',1)[0]
d=sqlite3.connect(':memory:');d.execute('PRAGMA foreign_keys=ON')
for s in re.findall(r'"(?:[^"\\]|\\.)*"',chunk):d.execute(json.loads(s))
d.execute("INSERT INTO users VALUES('u','admin','ADMIN','salt','hash')")
d.execute("INSERT INTO orders VALUES('o','u',1,'ACTIVE','T1','{}',0)")
d.execute("UPDATE orders SET status='CLOSED_UNPAID' WHERE id='o'")
try:d.execute("INSERT INTO orders VALUES('o2','u',1,'ACTIVE','T1','{}',0)");raise AssertionError('unpaid table released')
except sqlite3.IntegrityError:pass
d.execute("UPDATE orders SET status='ACTIVE' WHERE id='o'")
d.execute("UPDATE orders SET status='CLOSED_UNPAID' WHERE id='o'")
d.execute("UPDATE orders SET status='PAID' WHERE id='o'")
d.execute("INSERT INTO orders VALUES('o2','u',1,'ACTIVE','T1','{}',0)")
d.commit();d.execute('BEGIN');d.execute("INSERT INTO entities VALUES('queueCounter','2026-12-11','{\"last\":1}')");d.rollback();assert not d.execute("SELECT * FROM entities WHERE kind='queueCounter'").fetchone()
d.execute("INSERT INTO entities VALUES('queueCounter','2026-12-11','{\"last\":1}')");d.execute("INSERT INTO entities VALUES('queueCounter','2026-12-12','{\"last\":1}')");assert d.execute("SELECT count(*) FROM entities WHERE kind='queueCounter'").fetchone()[0]==2
assert d.execute('PRAGMA quick_check').fetchone()[0]=='ok'
print('PASS: unpaid table uniqueness, release on paid, counter storage by day and transaction rollback (desktop SQLite)')
