package com.raisakitchen.management;
import android.database.sqlite.SQLiteDatabase;
import org.json.*;
import java.util.*;
final class BillEvents {
 static boolean recipient(String role){return Arrays.asList("ADMIN","MANAGER","CASHIER").contains(role);}
 static JSONObject settings(SQLiteDatabase d){JSONObject x=Store.entity(d,"setting","notifications");if(x==null)x=J.obj("enabled",true,"sound",true,"vibration",true,"ADMIN",true,"MANAGER",true,"CASHIER",true); Alerts165.put(x,"repeat",0);return x;}
 static JSONObject validate(JSONObject q)throws Exception{long repeat=0; /* Legacy clients may submit a repeat value; always disable it. */return J.obj("enabled",q.optBoolean("enabled"),"sound",q.optBoolean("sound"),"vibration",q.optBoolean("vibration"),"repeat",repeat,"ADMIN",q.optBoolean("ADMIN"),"MANAGER",q.optBoolean("MANAGER"),"CASHIER",q.optBoolean("CASHIER"));}
 static String id(JSONObject o){return o.optString("billEventId","legacy-"+o.optString("id"));}
 static JSONObject list(SQLiteDatabase d,Engine.Session s){J.check(recipient(s.role()),"Bill notification permission denied");JSONObject cfg=settings(d);JSONArray out=new JSONArray();if(cfg.optBoolean("enabled",true)&&cfg.optBoolean(s.role(),true)&&Access.has(d,s,"CLOSE")){JSONArray rows=Store.jsonRows(d,"SELECT data FROM orders WHERE status='ACTIVE' ORDER BY updated DESC");for(int i=0;i<rows.length();i++){JSONObject o=rows.optJSONObject(i);if(o==null||!o.optBoolean("billRequested")||o.optLong("billAcknowledgedAt")!=0||!Access.canSee(d,s,o))continue;out.put(J.obj("event",id(o),"id",o.optString("id"),"table",o.optString("tableName",o.optString("type")),"queue",o.optString("queue"),"waiter",o.optString("billRequestedBy",o.optString("waiter")),"total",o.optLong("total"),"currency",o.optString("currency","BDT"),"time",o.optLong("billRequestedAt",o.optLong("updated"))));}}return J.obj("ok",true,"settings",cfg,"events",out);}
}
