package com.raisakitchen.management;
import android.database.sqlite.SQLiteDatabase;
import org.json.*;
/** Independent service handover policy. Financial state and preparation state remain distinct. */
final class Workflow163 {
 static final String KEY="workflow163";
 static final String[] TYPES={"DINE_IN","PICKUP","DELIVERY"};
 static JSONObject defaults(String type){return J.obj("bypass",true,"autoReady",true,"show",true,"requirePay","PICKUP".equals(type),"confirm",true,"direct",true,"requireRider",false);}
 static JSONObject config(SQLiteDatabase d){JSONObject x=Store.entity(d,"setting",KEY),out=J.obj();try{for(String t:TYPES){JSONObject a=x==null?null:x.optJSONObject(t),v=defaults(t);if(a!=null)for(String k:new String[]{"bypass","autoReady","show","requirePay","confirm","direct","requireRider"})v.put(k,a.optBoolean(k,v.optBoolean(k)));out.put(t,v);}}catch(JSONException e){throw new IllegalStateException(e);}return out;}
 static JSONObject policy(SQLiteDatabase d,JSONObject o){return config(d).optJSONObject(o.optString("type"));}
 static JSONObject validate(JSONObject q)throws Exception{JSONObject out=J.obj();for(String t:TYPES){JSONObject a=q.getJSONObject(t),v=J.obj();for(String k:new String[]{"bypass","autoReady","show","requirePay","confirm","direct","requireRider"}){J.check(a.opt(k) instanceof Boolean,"Invalid workflow setting: "+k);v.put(k,a.optBoolean(k));}out.put(t,v);}return out;}
 static boolean ready(JSONObject o){return "READY".equals(o.optString("kitchen"))||"SERVED".equals(o.optString("kitchen"));}
 static boolean allowed(SQLiteDatabase d,JSONObject o){JSONObject c=policy(d,o);return c!=null&&(c.optBoolean("bypass")||ready(o));}
 static boolean paymentAllowed(SQLiteDatabase d,JSONObject o){JSONObject c=policy(d,o);return c!=null&&(!c.optBoolean("requirePay")||Engine.paid(o)>=o.optLong("total"));}
 static boolean completeAllowed(SQLiteDatabase d,JSONObject o){return allowed(d,o)&&paymentAllowed(d,o);}
 static void check(SQLiteDatabase d,JSONObject o){J.check(allowed(d,o),"Kitchen must mark order ready first");J.check(paymentAllowed(d,o),"Full payment required before completion");}
 static void autoReady(SQLiteDatabase d,Engine.Session s,JSONObject o)throws Exception{if(!ready(o)&&policy(d,o).optBoolean("autoReady")){o.put("kitchen","READY");o.put("readyAt",J.now());o.put("readyEventId",J.id());Engine.activity(o,s,"AUTO_READY_ON_HANDOVER");}}
 static boolean handed(JSONObject o){return "COLLECTED".equals(o.optString("fulfillment"))||"DELIVERED".equals(o.optString("fulfillment"));}
 static boolean manualAllowed(SQLiteDatabase d,JSONObject o){return !"DELIVERY".equals(o.optString("type"))||!policy(d,o).optBoolean("requireRider");}
 static void direct(SQLiteDatabase d,JSONObject o){J.check(policy(d,o).optBoolean("direct")||"OUT_FOR_DELIVERY".equals(o.optString("fulfillment")),"Mark picked up first");}
}
