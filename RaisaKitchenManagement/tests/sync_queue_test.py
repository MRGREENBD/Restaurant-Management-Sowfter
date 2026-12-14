"""Test the actual queue selection SQL against SQLite, not Android transport."""
from pathlib import Path
import sqlite3,re
root=Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management'
store=(root/'Store.java').read_text();activity=(root/'MainActivity.java').read_text()
create=re.search(r'"(CREATE TABLE pending[^"\n]+)"',store).group(1)
query=re.search(r'"(SELECT id,data FROM pending WHERE scope=\? AND state=\'PENDING\' ORDER BY created,rowid)"',activity).group(1)
db=sqlite3.connect(':memory:');db.execute(create)
for i in range(25): db.execute('INSERT INTO pending(id,scope,data,state,created) VALUES(?,?,?,?,?)',(str(i),'a','{}','REJECTED',i))
for i,scope in [(25,'b'),(26,'a'),(27,'a')]:db.execute('INSERT INTO pending(id,scope,data,created) VALUES(?,?,?,?)',(str(i),scope,'{}',i))
assert db.execute(query,('a',)).fetchone()[0]=='26'
db.execute("DELETE FROM pending WHERE id='26' AND scope='a'")
assert db.execute(query,('a',)).fetchone()[0]=='27'
assert db.execute(query,('b',)).fetchone()[0]=='25'
assert db.execute("SELECT COUNT(*) FROM pending WHERE state='REJECTED'").fetchone()[0]==25
print('PASS: actual queue SQL skips 25 rejected rows, FIFO and scope isolation')
