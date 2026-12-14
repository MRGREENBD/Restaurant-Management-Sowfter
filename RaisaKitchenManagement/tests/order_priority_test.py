"""Actual ordered SQL; state window model mirrors Engine.state, not an Android test."""
from pathlib import Path
import sqlite3, json, re
j=Path(__file__).resolve().parents[1]/'app/src/main/java/com/raisakitchen/management'
d=sqlite3.connect(':memory:')
for s in re.findall(r'"(?:[^"\\]|\\.)*"',(j/'Store.java').read_text().split('SCHEMA={',1)[1].split('};',1)[0]):d.execute(json.loads(s))
d.execute("INSERT INTO users VALUES('u','admin','ADMIN','salt','hash')")
queries=[re.search(r'"(SELECT data FROM orders ORDER BY CASE WHEN [^"]+)"',(j/f).read_text()).group(1) for f in ['Engine.java','SalesReport.java']]
def add(i,status,updated,typ='DINE_IN',fulfillment='PENDING'):
 o={'id':i,'status':status,'type':typ,'updated':updated,'fulfillment':fulfillment};d.execute('INSERT INTO orders VALUES(?,?,?,?,?,?,?)',(i,'u',1,status,None,json.dumps(o),updated))
def active(o):return o['status'] in ('ACTIVE','CLOSED_UNPAID') or o['status']=='PAID' and ((o.get('type')=='PICKUP' and o.get('fulfillment')!='COLLECTED') or (o.get('type')=='DELIVERY' and o.get('fulfillment')!='DELIVERED'))
def rows(q):return [json.loads(x[0]) for x in d.execute(q)]
add('active','ACTIVE',1);add('partial','CLOSED_UNPAID',2,'DELIVERY');add('paid','PAID',10,'PICKUP','COLLECTED');add('cancelled','CANCELLED',20)
for q in queries:assert [x['id'] for x in rows(q)]==['partial','active','paid','cancelled']
d.execute("UPDATE orders SET status='PAID',updated=30,data=? WHERE id='partial'",(json.dumps({'id':'partial','status':'PAID','type':'DELIVERY','fulfillment':'DELIVERED'}),))
for q in queries:assert [x['id'] for x in rows(q)]==['active','partial','paid','cancelled']
for i in range(350):add('a'+str(i),'ACTIVE',100+i)
for i in range(320):add('p'+str(i),'PAID',500+i)
add('prepaid_pickup','PAID',1,'PICKUP');add('prepaid_delivery','PAID',1,'DELIVERY')
allrows=rows(queries[0]);hist=0;visible=[]
for o in allrows:
 if active(o):visible.append(o)
 elif hist<300:visible.append(o);hist+=1
assert len(visible)==653 and sum(active(o) for o in visible)==353
assert all(o['status']=='ACTIVE' for o in visible[:351]);assert {'prepaid_pickup','prepaid_delivery'}<=set(o['id'] for o in visible)
assert len(rows(queries[1]))==676
print('PASS: actual order/history SQL priority, >300 active orders, prepaid live orders outside history window; full history retained (state filtering modeled)')
