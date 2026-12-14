"""Verify SQL schema and core SQLite constraints on desktop SQLite, not Android."""
import sqlite3, pathlib, re, json
src=pathlib.Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management/Store.java'
chunk=src.read_text().split('SCHEMA={',1)[1].split('};',1)[0]
sql=[json.loads(x) for x in re.findall(r'"(?:[^"\\]|\\.)*"',chunk)]
d=sqlite3.connect(':memory:');d.execute('PRAGMA foreign_keys=ON')
for s in sql:d.execute(s)
d.execute("INSERT INTO users VALUES('u','admin','ADMIN','salt','hash')")
d.execute("INSERT INTO orders VALUES('o','u',1,'ACTIVE','T1','{}',0)")
try:d.execute("INSERT INTO orders VALUES('o2','u',1,'ACTIVE','T1','{}',0)");raise AssertionError('Double occupied table allowed')
except sqlite3.IntegrityError:pass
try:d.execute("INSERT INTO orders VALUES('o3','missing',1,'ACTIVE','T2','{}',0)");raise AssertionError('Foreign key failed')
except sqlite3.IntegrityError:pass
d.execute("INSERT INTO operations VALUES('op','u','{}')")
try:d.execute("INSERT INTO operations VALUES('op','u','{}')");raise AssertionError('Duplicate idempotency key allowed')
except sqlite3.IntegrityError:pass
d.commit();d.execute('BEGIN');d.execute("INSERT INTO print_jobs(id,order_id,role,state,payload,created) VALUES('p','o','KITCHEN','PENDING','{}',0)");d.rollback();assert d.execute('SELECT count(*) FROM print_jobs').fetchone()[0]==0
assert d.execute('PRAGMA quick_check').fetchone()[0]=='ok'
print(f'SQL schema: {len(sql)} statements; foreign keys, active table uniqueness, operation uniqueness, rollback and quick_check PASS')
