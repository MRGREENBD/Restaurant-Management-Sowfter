from pathlib import Path
import sqlite3,json,re
root=Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management'
db=sqlite3.connect(':memory:')
for s in re.findall(r'"(?:[^"\\]|\\.)*"',(root/'Store.java').read_text().split('SCHEMA={',1)[1].split('};',1)[0]):db.execute(json.loads(s))
db.execute("INSERT INTO users VALUES('u','admin','ADMIN','s','h')");db.execute("INSERT INTO orders VALUES('o','u',1,'PAID',null,'{}',0)")
for id,title,created in [('drawer-old','CASH DRAWER',100),('drawer-new','CASH DRAWER',110),('receipt','PAID RECEIPT',100)]:db.execute("INSERT INTO print_jobs(id,order_id,role,state,payload,created) VALUES(?,'o','RECEIPT','PENDING',?,?)",(id,json.dumps({'title':title},separators=(',',':')),created))
sql=re.search(r'"(UPDATE print_jobs SET state=\'EXPIRED\',error=error[^"\n]+)"',(root/'PrintExpiry.java').read_text()).group(1)
db.execute(sql,('%"title":"CASH DRAWER"%',100));assert dict(db.execute('SELECT id,state FROM print_jobs'))=={'drawer-old':'EXPIRED','drawer-new':'PENDING','receipt':'PENDING'}
assert db.execute('SELECT count(*) FROM print_jobs').fetchone()[0]==3
print('PASS: drawer expiry does not affect receipt; all original records retained.')
