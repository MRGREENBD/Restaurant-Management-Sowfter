"""Desktop SQLite: source live query and persistent history; Java predicates tested by UI mirror separately."""
from pathlib import Path
import sqlite3,json,re
root=Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management'
flow=(root/'OrderFlow.java').read_text(); report=(root/'SalesReport.java').read_text()
query=re.search(r'LIVE_SQL="([^"]+)"',flow).group(1)
conn=sqlite3.connect(':memory:')
for s in re.findall(r'"(?:[^"\\]|\\.)*"',(root/'Store.java').read_text().split('SCHEMA={',1)[1].split('};',1)[0]):conn.execute(json.loads(s))
conn.execute("INSERT INTO users VALUES('u','admin','ADMIN','salt','hash')")
for i,typ in enumerate(['DINE_IN','PICKUP','DELIVERY']):
 for j,status in enumerate(['ACTIVE','CLOSED_UNPAID','PAID','CANCELLED']):
  ident=f'{i}-{j}'; row={'id':ident,'type':typ,'status':status,'total':1000,'paid':1000 if status=='PAID' else 500 if status=='CLOSED_UNPAID' else 0,'kitchen':'QUEUED','created':1,'updated':1}
  conn.execute('INSERT INTO orders VALUES(?,?,?,?,?,?,?)',(ident,'u',1,status,None,json.dumps(row),1))
rows=[json.loads(r[0]) for r in conn.execute(query)];assert len(rows)==9;assert all(r['status']!='CANCELLED' for r in rows)
assert 'kitchenVisible(o)' in flow and 'displayVisible(o)' in flow
query=re.search(r'"(SELECT data FROM orders ORDER BY CASE WHEN [^"]+)"',report).group(1)
rows=[json.loads(r[0]) for r in conn.execute(query)];assert len(rows)==12 and sum(r['status']=='PAID' for r in rows)==3
assert conn.execute('PRAGMA quick_check').fetchone()[0]=='ok'
print('PASS: live candidate SQL includes prepaid orders, excludes cancelled; all 12 history records retained.')
