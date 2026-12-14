from pathlib import Path
root=Path(__file__).resolve().parents[1]
p=root/'app/src/main/java/com/raisakitchen/management'
js=(root/'app/src/main/assets/app.js').read_text()
thermal=(p/'Printer.java').read_text();pdf=(p/'ReceiptPdf.java').read_text();rules=(p/'ReceiptRules.java').read_text();engine=(p/'Engine.java').read_text();activity=(p/'MainActivity.java').read_text()
assert 'Order reference' not in pdf and 'o.optString("id")' not in thermal and 'o.optString("id")' not in pdf
assert 'optString("queue"' in thermal and 'optString("queue"' in pdf
assert 'verifyCode' not in js and 'verifyCode' not in activity
assert 'Discovery.direct(this,java.net.InetAddress.getByName(host))' in activity and 'checkHost(host,pin)' in activity
assert 'p.equals(old)||old.equals(r.optString("previousPin"))' in activity
for k in ['showLogo','showAddress','showPhone','showQueue','showTable','showWaiter','showQty','showUnit','showBreakdown','showFooter']:
 assert k in rules and k in js and k in pdf and k in thermal,k
assert 'receiptStyle",ReceiptRules.settings(d)' in engine
assert 'Math.multiplyExact(l.optLong("price"),qty)' in thermal and 'Engine.payments(o)' in thermal and 'Engine.payments(o)' in pdf
print('PASS: source assertions for short receipt queue, optional fields, internal ID omission, LAN check and saved TLS pin; not Android rendering or network integration')
