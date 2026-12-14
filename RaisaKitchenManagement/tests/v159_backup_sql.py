import sqlite3,re,json
from pathlib import Path
s=(Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management/Store.java').read_text()
block=s.split('static final String[] SCHEMA={',1)[1].split('};',1)[0]
d=sqlite3.connect(':memory:');d.execute('PRAGMA foreign_keys=ON')
for sql in re.findall(r'"(CREATE [^"]+)"',block): d.execute(sql)
d.execute("CREATE TABLE IF NOT EXISTS login_sessions(token_hash TEXT PRIMARY KEY,user_id TEXT NOT NULL REFERENCES users(id),created INTEGER NOT NULL)")
d.execute("INSERT INTO users VALUES('u','admin','ADMIN','s','h')")
d.execute("INSERT INTO entities VALUES('setting','branding','{}')")
d.execute("INSERT INTO entities VALUES('category','c','{}')")
d.execute("INSERT INTO orders VALUES('o','u',1,'PAID',NULL,'{}',1)")
d.execute("INSERT INTO login_sessions VALUES('t','u',1)")
d.commit()
tables=['users','entities','orders','operations','audit','print_jobs','pending','cache','drafts']
before={t:d.execute('SELECT * FROM '+t).fetchall() for t in tables}
def replace(snapshot):
 with d:
  d.execute('DELETE FROM login_sessions')
  for t in reversed(tables):d.execute('DELETE FROM '+t)
  for t in tables:
   for row in snapshot[t]:d.execute('INSERT INTO '+t+' VALUES('+','.join('?' for _ in row)+')',row)
  assert d.execute('PRAGMA foreign_key_check').fetchall()==[]
  assert d.execute('PRAGMA integrity_check').fetchone()==('ok',)
bad=dict(before);bad['orders']=[('bad','missing',1,'PAID',None,'{}',1)]
try:replace(bad);raise AssertionError('expected FK rejection')
except sqlite3.IntegrityError:pass
assert {t:d.execute('SELECT * FROM '+t).fetchall() for t in tables}==before
assert d.execute('SELECT count(*) FROM login_sessions').fetchone()==(1,)
replace(before)
assert d.execute('SELECT count(*) FROM login_sessions').fetchone()==(0,)
assert d.execute('SELECT count(*) FROM orders').fetchone()==(1,)
with d:
 for t in ['print_jobs','orders','operations','pending','cache','drafts','audit']: d.execute('DELETE FROM '+t)
 d.execute("DELETE FROM entities WHERE kind NOT IN ('setting','category','item','table','printer','permissions','profile','userDisabled')")
assert d.execute('SELECT count(*) FROM orders').fetchone()==(0,)
assert d.execute('SELECT count(*) FROM users').fetchone()==(1,)
assert d.execute('SELECT count(*) FROM entities').fetchone()==(2,)
print('PASS: SQLite replacement transaction, FK failure rollback including sessions, successful restore revokes session, business reset preserves users/menu/settings (desktop model, not native execution)')
