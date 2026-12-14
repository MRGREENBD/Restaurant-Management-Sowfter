package com.raisakitchen.management;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import org.json.*;
import java.util.*;
final class KotSearch {
 static JSONObject run(SQLiteDatabase d,Engine.Session s,JSONObject q)throws Exception{
  Access.require(d,s,"KOT_SEARCH");if(q.has("orderId"))return detail(d,s,q);String term=J.text(q,"query",120).trim().replaceFirst("^#", "").toLowerCase(Locale.ROOT);long skip=Math.max(0,q.optLong("offset",0));JSONArray rows=new JSONArray();long count=0;
  boolean kitchen="KITCHEN".equals(s.role()),history=RolePolicy.historyStaff(s.role())&&Access.has(d,s,"HISTORY");
  try(Cursor c=d.rawQuery("SELECT data FROM orders ORDER BY updated DESC,id ASC",null)){while(c.moveToNext()){JSONObject o=J.parse(c.getString(0));if(!history&&!OrderFlow.active(o))continue;if(kitchen?!OrderFlow.kitchenVisible(o):!Access.canSee(d,s,o))continue;JSONArray lines=new JSONArray();StringBuilder hay=new StringBuilder(o.optString("queue")+" "+o.optString("queueDate")+" "+o.optString("tableName")+" "+o.optString("type"));if(!kitchen&&RolePolicy.historyStaff(s.role()))hay.append(" ").append(o.optString("phone")).append(" ").append(o.optString("name"));for(int i=0;i<J.arr(o,"items").length();i++){JSONObject l=J.arr(o,"items").getJSONObject(i);hay.append(" ").append(l.optString("name"));lines.put(J.obj("name",l.optString("name"),"qty",l.optInt("qty"),"portion",l.optString("portion")));}if(!hay.toString().toLowerCase(Locale.ROOT).contains(term))continue;if(count++<skip)continue;if(rows.length()<50)rows.put(J.obj("id",o.optString("id"),"queue",o.optString("queue"),"queueDate",o.optString("queueDate"),"type",o.optString("type"),"tableName",o.optString("tableName"),"kitchen",o.optString("kitchen"),"status",o.optString("status"),"items",lines,"active",OrderFlow.kitchenVisible(o)));}}
  return J.obj("ok",true,"rows",rows,"count",count,"offset",skip);
 }
 /** Fetch only the requested order, independent of the recent state/history limit. */
 static JSONObject detail(SQLiteDatabase d,Engine.Session s,JSONObject q)throws Exception{
  Access.require(d,s,"KOT_SEARCH");
  J.check(RolePolicy.historyStaff(s.role()),"KOT management restricted to cashier, manager or admin");
  JSONObject o=Store.order(d,J.req(q,"orderId",80));
  Access.orderAccess(d,s,o);
  if("PAID".equals(o.optString("status")))Access.require(d,s,"HISTORY");
  o.put("receiptState",ReceiptRules.status(d,o));
  return J.obj("ok",true,"order",o);
 }
 static JSONArray deliveryTotals(SQLiteDatabase d,Engine.Session s)throws Exception{Map<String,long[]> totals=new LinkedHashMap<>();java.time.LocalDate today=SalesReport.day(J.now());try(Cursor c=d.rawQuery("SELECT data FROM orders WHERE table_id IS NULL AND status<>'CANCELLED'",null)){while(c.moveToNext()){JSONObject o=J.parse(c.getString(0));if(!"DELIVERY".equals(o.optString("type"))||!today.equals(SalesReport.day(o.optLong("created")))||!Access.canSee(d,s,o))continue;long[] x=totals.computeIfAbsent(o.optString("currency","BDT"),k->new long[6]);x[0]++;for(int i=0;i<J.arr(o,"items").length();i++)x[1]+=J.arr(o,"items").getJSONObject(i).optLong("qty");x[2]+=o.optLong("total");x[5]+=o.optLong("deliveryCharge");x[3]+=Engine.paid(o);x[4]+=Math.max(0,o.optLong("total")-Engine.paid(o));}}JSONArray result=new JSONArray();for(Map.Entry<String,long[]> entry:totals.entrySet()){long[] x=entry.getValue();result.put(J.obj("currency",entry.getKey(),"count",x[0],"qty",x[1],"total",x[2],"paid",x[3],"due",x[4],"deliveryCharge",x[5]));}return result;}
}
