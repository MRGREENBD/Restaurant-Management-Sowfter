package com.raisakitchen.management;
import org.json.*;
import android.database.sqlite.SQLiteDatabase;
final class QuickPolicy {
 static JSONObject payments(SQLiteDatabase d){JSONObject x=Store.entity(d,"setting","payments");return x==null?J.obj("CASH",true,"BKASH",true,"CARD",true):x;}
 static JSONObject discounts(SQLiteDatabase d){JSONObject x=Store.entity(d,"setting","discount");return x==null?J.obj("percent",true,"fixed",true,"maxBps",10000):x;}
 static JSONObject paymentSettings(JSONObject q){boolean c=q.optBoolean("CASH"),b=q.optBoolean("BKASH"),a=q.optBoolean("CARD");J.check(c||b||a,"At least one payment method required");return J.obj("CASH",c,"BKASH",b,"CARD",a);}
 static JSONObject discountSettings(JSONObject q){long max=J.number(q,"maxBps",0,10000),auto=q.has("autoBps")?J.number(q,"autoBps",0,10000):0;boolean enabled=q.optBoolean("autoEnabled");J.check(!enabled||(auto>0&&auto<=max&&q.optBoolean("percent")),"Automatic discount requires enabled percentage discount within maximum");return J.obj("percent",q.optBoolean("percent"),"fixed",q.optBoolean("fixed"),"maxBps",max,"autoEnabled",enabled,"autoBps",auto);}
 static long discount(long subtotal,long bps,long fixed){J.check(bps==0||fixed==0,"Choose one discount type");return fixed>0?Math.min(subtotal,fixed):Math.addExact(Math.multiplyExact(subtotal,bps),5000)/10000;}
 static void checkDiscount(JSONObject cfg,long subtotal,long bps,long fixed,long discount){if(discount==0)return;J.check(fixed>0?cfg.optBoolean("fixed",true):cfg.optBoolean("percent",true),"Discount type disabled");long max=cfg.optLong("maxBps",10000);J.check(bps<=max&&discount<=discount(subtotal,max,0),"Discount exceeds admin limit");}
}
