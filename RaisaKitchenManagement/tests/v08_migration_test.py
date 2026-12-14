"""Desktop SQLite migration model. Not an Android SQLiteOpenHelper test."""
import sqlite3,re
from pathlib import Path
src=(Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management/Store.java').read_text()
new=re.findall(r'^\s*"(CREATE [^"]+)"',src,re.M)
old=[s.replace("'ADMIN','MANAGER','CASHIER','WAITER','KITCHEN'","'ADMIN','MANAGER','WAITER','KITCHEN'") for s in new]
c=sqlite3.connect(':memory:');c.execute('PRAGMA foreign_keys=ON')
for sql in old:c.execute(sql)
c.execute("INSERT INTO users VALUES('u','manager','MANAGER','salt','hash')")
c.execute("INSERT INTO orders VALUES('o','u',1,'ACTIVE','T1','{}',0)")
c.execute("INSERT INTO operations VALUES('op','u','{}')")
c.execute("INSERT INTO print_jobs(id,order_id,role,state,payload,created) VALUES('p','o','KITCHEN','PENDING','{}',0)");c.commit()
c.execute('PRAGMA foreign_keys=OFF');c.execute('BEGIN');c.execute(new[0].replace('CREATE TABLE users(','CREATE TABLE users_v4('));c.execute('INSERT INTO users_v4 SELECT * FROM users');c.execute('DROP TABLE users');c.execute('ALTER TABLE users_v4 RENAME TO users');assert not c.execute('PRAGMA foreign_key_check').fetchall();c.commit();c.execute('PRAGMA foreign_keys=ON');c.execute("INSERT INTO users VALUES('c','cashier','CASHIER','s','h')")
assert c.execute('SELECT owner FROM orders').fetchone()==('u',);assert c.execute('SELECT actor FROM operations').fetchone()==('u',);assert c.execute('SELECT order_id FROM print_jobs').fetchone()==('o',);assert c.execute('PRAGMA integrity_check').fetchone()==('ok',)
print('PASS: schema 3→4 role migration preserves users, orders, operations and print jobs; cashier accepted')
