"""Actual schema, two desktop SQLite connections; not an Android/HTTP concurrency test."""
from pathlib import Path
import sqlite3,re,json,tempfile,threading,concurrent.futures
s=(Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management/Store.java').read_text().split('SCHEMA={',1)[1].split('};',1)[0]
with tempfile.TemporaryDirectory() as tmp:
 path=str(Path(tmp)/'test.db');d=sqlite3.connect(path)
 for x in re.findall(r'"(?:[^"\\]|\\.)*"',s):d.execute(json.loads(x))
 d.execute("INSERT INTO users VALUES('u','admin','ADMIN','salt','hash')");d.commit();barrier=threading.Barrier(2)
 def attempt(oid):
  c=sqlite3.connect(path,timeout=10);c.execute('PRAGMA foreign_keys=ON');barrier.wait()
  try:
   c.execute('BEGIN IMMEDIATE');c.execute("INSERT INTO orders VALUES(?,'u',1,'ACTIVE','T1','{}',0)",(oid,));c.commit();return True
  except sqlite3.IntegrityError:c.rollback();return False
  finally:c.close()
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex: results=list(ex.map(attempt,['a','b']))
 assert sum(results)==1;assert d.execute("SELECT count(*) FROM orders WHERE table_id='T1'").fetchone()[0]==1;assert d.execute('PRAGMA quick_check').fetchone()[0]=='ok';d.close()
print('PASS: simultaneous active-table inserts on two SQLite connections; one committed, one rejected')
