package com.raisakitchen.management;
import android.database.sqlite.SQLiteDatabase;import org.json.*;
/** Delivery fee in BDT minor units; not part of food discount or food VAT. */
final class DeliveryCharge {
 static final long MAX=100000000;
 static JSONObject settings(SQLiteDatabase d){JSONObject x=Store.entity(d,"setting","deliveryCharge");return x==null?J.obj("enabled",false,"mode","FIXED","fixed",0,"allowWaiver",false,"freeEnabled",false,"threshold",150000):x;}
 static JSONObject validate(JSONObject q){String mode=J.req(q,"mode",10);J.check(mode.equals("FIXED")||mode.equals("MANUAL"),"Invalid delivery charge mode");return J.obj("enabled",q.optBoolean("enabled"),"mode",mode,"fixed",J.number(q,"fixed",0,MAX),"allowWaiver",q.optBoolean("allowWaiver"),"freeEnabled",q.optBoolean("freeEnabled"),"threshold",J.number(q,"threshold",1,MAX));}
 static long calculate(JSONObject cfg,JSONObject old,JSONObject q,String type,String currency,long subtotal,boolean authorized){
  if(!"DELIVERY".equals(type)||!"BDT".equals(currency))return 0;
  long prior=old==null?0:old.optLong("deliveryCharge");boolean enabled=cfg.optBoolean("enabled"),waive=q.optBoolean("deliveryWaive"),manual=cfg.optString("mode").equals("MANUAL"),free=cfg.optBoolean("freeEnabled")&&subtotal>=cfg.optLong("threshold",Long.MAX_VALUE);
  long fee=prior;
  if(old==null&&enabled){if(waive){J.check(authorized,"Delivery charge waiver denied");fee=0;}else if(free)fee=0;else if(manual)fee=J.number(q,"deliveryManual",1,MAX);else fee=cfg.optLong("fixed");}
  if(old!=null&&enabled){if(waive){J.check(authorized,"Delivery charge waiver denied");fee=0;}else if(q.optBoolean("deliveryEdit")){J.check(authorized&&manual,"Delivery charge edit denied");fee=J.number(q,"deliveryManual",1,MAX);}}
  J.check(fee>=0&&fee<=MAX,"Invalid delivery charge");
  if(enabled||prior>0||q.has("expectedDeliveryCharge"))J.check(q.has("expectedDeliveryCharge")&&J.number(q,"expectedDeliveryCharge",0,MAX)==fee,"Delivery charge changed; review order and try again");
  return fee;
 }
}
