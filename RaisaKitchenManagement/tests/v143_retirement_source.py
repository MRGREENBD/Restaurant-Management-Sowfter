"""Source/schema assertions + desktop SQLite model; no Android runtime claim."""
from pathlib import Path
import re,json,sqlite3
r=Path(__file__).resolve().parents[1];j=r/'app/src/main/java/com/raisakitchen/management';a=r/'app/src/main/assets';engine=(j/'Engine.java').read_text();ui=(a/'app.js').read_text();css=(a/'style.css').read_text()
assert not (j/'Inventory.java').exists()
assert not re.search(r'\bInventory\.|case "stock|case "inventory|stockPanel\(|stockHeader\(|stockData\(|stockCanView\(|stockCanEdit\(|stockInline\(',engine+ui)
assert 'inventory' not in ui.lower() and 'inventory' not in css.lower()
assert 'pollStock' not in (j/'BillMonitorService.java').read_text()
assert engine.index('RetiredData.removedAction(action)')<engine.index('SELECT result FROM operations')
assert 'PROTOCOL=35' in (j/'Wire.java').read_text()
assert int(re.search(r'versionCode\s+(\d+)', (r/'app/build.gradle').read_text()).group(1)) >= 67
assert 'RetiredData.clean(result)' in (j/'MainActivity.java').read_text()
assert 'LOAD_NO_CACHE' in (j/'MainActivity.java').read_text()
assert 'if(qty>snap.optLong("qty"))' in engine
store=(j/'Store.java').read_text();assert 'super(c,"raisa.db",null,6)' in store
schema=store.split('SCHEMA={',1)[1].split('};',1)[0];d=sqlite3.connect(':memory:');d.execute('PRAGMA foreign_keys=ON')
for v in re.findall(r'"(?:[^"\\]|\\.)*"',schema):d.execute(json.loads(v))
d.execute("INSERT INTO users VALUES('u','admin','ADMIN','salt','hash')")
legacy=[('setting','inventory134',json.dumps({'enabled':True})),('stockPool134','p',json.dumps({'balance':0})),('stockRule134','I1',json.dumps({'mode':'RECIPE'})),('stockMovement134','m',json.dumps({'amount':1}))]
d.executemany('INSERT INTO entities VALUES(?,?,?)',legacy)
old={'id':'o','total':30000,'paid':10000,'stockPrepared134':True,'items':[{'item':'I1','qty':1,'price':30000,'stockLots134':[]}]} ;d.execute("INSERT INTO orders VALUES('o','u',1,'ACTIVE','T1',?,0)",(json.dumps(old),));d.commit()
# The schema has no new migration; legacy rows can coexist with normal menu/order records.
d.execute("INSERT INTO entities VALUES('item','I1','{}')");d.execute("INSERT INTO orders VALUES('new','u',1,'ACTIVE','T2','{}',0)");d.execute("INSERT INTO operations VALUES('op','u','{}')");d.commit();assert d.execute("SELECT data FROM orders WHERE id='o'").fetchone()[0]==json.dumps(old)
assert all(d.execute('SELECT data FROM entities WHERE kind=? AND id=?',(k,i)).fetchone()[0]==v for k,i,v in legacy)
assert d.execute('PRAGMA quick_check').fetchone()[0]=='ok';assert not d.execute('PRAGMA foreign_key_check').fetchall()
print('PASS: retired UI/handlers absent, old requests gated before replay, version/cache guards, updated schema and legacy/restaurant records coexist (desktop model)')
