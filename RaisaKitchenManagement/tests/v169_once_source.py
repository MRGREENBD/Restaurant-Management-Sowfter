from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
p=root/'app/src/main/java/com/raisakitchen/management'
s=(p/'BillMonitorService.java').read_text()
b=(p/'BillEvents.java').read_text()
a=(p/'Alerts165.java').read_text()
j=(root/'app/src/main/assets/app.js').read_text()
assert 'if(ledger.contains(receipt))continue;' in s
claim=s.index('if(!ledger.edit().putLong(receipt,localNow).commit())')
assert claim<s.index('if(post(ev,cfg,tag))posted++;',claim)
assert 'synchronized(RECEIPT_LOCK)' in s
assert 'lastCleanup' not in s and 'ed.remove(x.getKey())' not in s
assert '.setOnlyAlertOnce(true)' in s
assert 'put(added,"repeat",0)' in a
assert 'Alerts165.put(x,"repeat",0)' in b and 'long repeat=0;' in b
assert 'updateBillRequests(draw&&!nativeAlertOwner169());updateWorkflowNotice(draw&&!nativeAlertOwner169());' in j
assert 'function nativeAlertOwner169(){return typeof Native' in j
assert '<select name="repeat">' not in j
assert 'System notification is the only visual alert' in s
assert 'if(localSound)MainActivity.playAlertSound169' in s
assert 'Alerts165.suppressForRole(role,ev)' in s
print('PASS: 13 source guards: durable claim before posting, no receipt expiry, single alert presentation, native-only event owner, legacy bill repeat forced off, Admin kitchen routing retained')
