package com.raisakitchen.management;
import android.database.sqlite.SQLiteDatabase;
import org.json.*;
import java.util.*;

final class OrderFlow {
 static final String LIVE_SQL="SELECT data FROM orders WHERE status IN ('ACTIVE','CLOSED_UNPAID','PAID') ORDER BY updated DESC";
 static JSONArray liveRows(SQLiteDatabase d,boolean kitchen){JSONArray out=new JSONArray();try(android.database.Cursor c=d.rawQuery(LIVE_SQL,null)){while(c.moveToNext()){JSONObject o=J.parse(c.getString(0));if(kitchen?kitchenVisible(o):displayVisible(o))out.put(o);}}return out;}
 static boolean active(JSONObject o){String st=o.optString("status"),type=o.optString("type"),f=o.optString("fulfillment");return "ACTIVE".equals(st)||"CLOSED_UNPAID".equals(st)||"PAID".equals(st)&&(("PICKUP".equals(type)&&!"COLLECTED".equals(f))||("DELIVERY".equals(type)&&!"DELIVERED".equals(f)));}
 static boolean kitchenVisible(JSONObject o){return !o.optBoolean("kitchenClosed")&&!"CLOSED_UNPAID".equals(o.optString("status"))&&active(o)&&!"COLLECTED".equals(o.optString("fulfillment"))&&!"DELIVERED".equals(o.optString("fulfillment"))&&!"OUT_FOR_DELIVERY".equals(o.optString("fulfillment"))&&!"SERVED".equals(o.optString("kitchen"));}
 static boolean displayVisible(JSONObject o){return active(o)&&!Arrays.asList("COLLECTED","DELIVERED").contains(o.optString("fulfillment"));}
 static boolean displayVisible(JSONObject o,JSONObject c,long now){if(!displayVisible(o))return false;String type=o.optString("type");if("DINE_IN".equals(type))return c.optBoolean("showDining",true);if("PICKUP".equals(type))return c.optBoolean("showPickup",true);if(!"DELIVERY".equals(type)||!c.optBoolean("showDelivery",false))return false;boolean ready=Arrays.asList("READY","SERVED").contains(o.optString("kitchen"));long at=readyTime(o,now);return !ready||now-at<Math.max(1,Math.min(180,c.optInt("deliveryMinutes",20)))*60000L;}
 static long readyTime(JSONObject o,long now){long at=o.optLong("readyAt",0);if(at>0)return at;JSONArray events=J.arr(o,"activity");for(int i=events.length()-1;i>=0;i--){JSONObject ev=events.optJSONObject(i);if(ev!=null&&"KITCHEN_READY".equals(ev.optString("action"))&&ev.optLong("time")>0)return ev.optLong("time");}return o.optLong("updated",o.optLong("created",now));}
 static boolean monitor(String role){return BillEvents.recipient(role)||"KITCHEN".equals(role)||"WAITER".equals(role)||"DRIVER".equals(role)||"MENU_DISPLAY".equals(role);}
 static JSONObject events(SQLiteDatabase d,Engine.Session s)throws Exception{
  JSONObject cfg=Store.entity(d,"setting","presentation");if(cfg==null)cfg=J.obj();JSONArray out=new JSONArray();boolean kitchen="KITCHEN".equals(s.role()),waiter="WAITER".equals(s.role());
  if(kitchen&&Access.has(d,s,"KITCHEN")||waiter&&Access.has(d,s,"DINING")){
   JSONArray rows=liveRows(d,kitchen);
   for(int i=0;i<rows.length();i++){JSONObject o=rows.getJSONObject(i);String k=o.optString("kitchen"),event="",kind="";
    if(kitchen&&kitchenVisible(o)&&"QUEUED".equals(k)&&cfg.optBoolean("kdsAlerts",true)){event=o.optString("kitchenEventId");if(event.isEmpty())event="legacy-kitchen-"+o.optString("id")+"-"+o.optInt("kotRevision",1);kind=o.optInt("kotRevision",1)>1?"KITCHEN_MODIFIED":"KITCHEN_NEW";}
    if(waiter&&cfg.optBoolean("kdsAlerts",true)&&"ACTIVE".equals(o.optString("status"))&&"DINE_IN".equals(o.optString("type"))&&s.id().equals(o.optString("owner"))&&"READY".equals(k)){event=o.optString("readyEventId");if(event.isEmpty())event="legacy-ready-"+o.optString("id")+"-"+readyTime(o,0);kind="FOOD_READY";}
    if(!event.isEmpty())out.put(J.obj("event",event,"kind",kind,"id",o.optString("id"),"queue",o.optString("queue"),"table",o.optString("tableName",o.optString("type")),"time",o.optLong("updated")));
   }
  }
  if(BillEvents.recipient(s.role()))return BillEvents.list(d,s);
  return J.obj("ok",true,"settings",J.obj("sound",cfg.optBoolean("kdsSound",true),"vibration",true,"repeat",0),"events",out);
 }
 static JSONObject config(SQLiteDatabase d){JSONObject c=Store.entity(d,"setting","customerDisplay");if(c==null)return J.obj("enabled",false,"code","");if(!DisplayPin.valid(c.optString("code"))){try{c.put("code",DisplayPin.generate(""));}catch(JSONException ex){throw new IllegalStateException(ex);}Store.put(d,"setting","customerDisplay",c);}return c;}
 static JSONObject display(SQLiteDatabase d,JSONObject q)throws Exception{
  JSONObject c=config(d);String code=q.optString("displayCode");J.check(c.optBoolean("enabled")&&DisplayPin.matches(code,c.optString("code")),"Display disabled or invalid code");
  JSONArray rows=liveRows(d,false);JSONArray safe=new JSONArray();
  for(int i=0;i<rows.length();i++){JSONObject o=rows.getJSONObject(i);String queue=o.optString("queue"),k=o.optString("kitchen","QUEUED"),f=o.optString("fulfillment","PENDING"),type=o.optString("type");if(!displayVisible(o,c,J.now())||queue.isEmpty()||!Arrays.asList("QUEUED","PREPARING","READY","SERVED").contains(k))continue;
   String status="OUT_FOR_DELIVERY".equals(f)?"READY":k;
   safe.put(J.obj("queue",queue,"date",o.optString("queueDate"),"status",status,"type",type));
  }
  return J.obj("ok",true,"restaurant",Engine.branding(d).optString("restaurant"),"orders",safe,"serverTime",J.now());
 }
 static JSONObject change(SQLiteDatabase d,JSONObject q){JSONObject old=config(d);String code=old.optString("code");if(!DisplayPin.valid(code)||q.optBoolean("rotate"))code=DisplayPin.generate(code);JSONObject c=J.obj("enabled",q.optBoolean("enabled"),"code",code,"showDining",q.optBoolean("showDining",old.optBoolean("showDining",true)),"showPickup",q.optBoolean("showPickup",old.optBoolean("showPickup",true)),"showDelivery",q.optBoolean("showDelivery",old.optBoolean("showDelivery",false)),"deliveryMinutes",Math.max(1,Math.min(180,q.optInt("deliveryMinutes",old.optInt("deliveryMinutes",20)))));Store.put(d,"setting","customerDisplay",c);return c;}
}
