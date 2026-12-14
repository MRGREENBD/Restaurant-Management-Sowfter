package com.raisakitchen.management;
import org.json.*;import java.util.*;import java.nio.charset.StandardCharsets;import java.security.MessageDigest;
/** Exact request identity for durable client operations. No passwords or transport credentials in digest. */
final class OperationReplay162 {
 static final String FIELD="_raisaReplay162";
 static boolean queued(String action){return Arrays.asList("order","billRequest","driverRequest","driverCancel","driverComplete","driverPickup163","settlementBulk166","settlementApply167","financialCancel173").contains(action);}
 static void atom(StringBuilder b,String tag,String s){b.append(tag).append(s.length()).append(':').append(s);}
 static void canonical(StringBuilder b,Object v,boolean root){
  if(v==null||v==JSONObject.NULL){b.append('N');return;}
  if(v instanceof JSONObject){JSONObject o=(JSONObject)v;List<String> keys=new ArrayList<>();for(Iterator<String> it=o.keys();it.hasNext();){String k=it.next();if(!root||!Arrays.asList("token","protocol","remoteAccessKey","adminPassword").contains(k))keys.add(k);}Collections.sort(keys);b.append('{');for(String k:keys){atom(b,"K",k);canonical(b,o.opt(k),false);}b.append('}');}
  else if(v instanceof JSONArray){JSONArray a=(JSONArray)v;b.append('[');for(int i=0;i<a.length();i++)canonical(b,a.opt(i),false);b.append(']');}
  else if(v instanceof Number)atom(b,"D",v.toString());else if(v instanceof Boolean)atom(b,"B",v.toString());else atom(b,"S",v.toString());
 }
 static String digest(JSONObject request)throws Exception{StringBuilder b=new StringBuilder();canonical(b,request,true);return J.hex(MessageDigest.getInstance("SHA-256").digest(b.toString().getBytes(StandardCharsets.UTF_8)));}
 static boolean hasFingerprint(JSONObject saved){return saved.has(FIELD);}
 static void verify(JSONObject saved,String digest){J.check(!digest.isEmpty()&&digest.equals(saved.optString(FIELD)),"Operation ID already used for different request");}
 static JSONObject record(JSONObject result,String digest)throws Exception{if(digest.isEmpty())return result;JSONObject stored=J.parse(result.toString());stored.put(FIELD,digest);return stored;}
 static JSONObject publicResult(JSONObject saved){saved.remove(FIELD);return saved;}
}
