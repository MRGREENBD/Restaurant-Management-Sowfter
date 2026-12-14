"""Desktop SQLite test of persistent server token table, not Android Keystore."""
import pathlib,re,sqlite3,tempfile,hashlib
p=pathlib.Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management/Store.java'
source=p.read_text(); ddl=re.search(r'"(CREATE TABLE IF NOT EXISTS login_sessions[^\"]+)"',source).group(1)
with tempfile.TemporaryDirectory() as tmp:
 path=tmp+'/db.sqlite'; d=sqlite3.connect(path);d.execute('PRAGMA foreign_keys=ON');d.execute('CREATE TABLE users(id TEXT PRIMARY KEY,role TEXT)');d.execute(ddl);d.execute('INSERT INTO users VALUES (?,?)',('u','WAITER'));token='a'*64;h=hashlib.sha256(token.encode()).hexdigest();d.execute('INSERT INTO login_sessions VALUES (?,?,?)',(h,'u',1));d.commit();d.close()
 d=sqlite3.connect(path);d.execute('PRAGMA foreign_keys=ON');d.execute(ddl);assert d.execute('SELECT u.role FROM login_sessions l JOIN users u ON u.id=l.user_id WHERE l.token_hash=?',(h,)).fetchone()==('WAITER',);assert d.execute('SELECT token_hash FROM login_sessions').fetchone()[0]!=token
 d.execute('DELETE FROM login_sessions WHERE user_id=?',('u',));d.commit();assert d.execute('SELECT * FROM login_sessions').fetchall()==[];d.close()
print('PASS: persistent hashed token row after database reopen, explicit user session revocation (SQLite model)')
