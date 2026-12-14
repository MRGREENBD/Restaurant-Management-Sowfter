#!/usr/bin/env bash
# Compile actual OrderFlow, Access and RolePolicy against minimal Android/JSON boundary doubles.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/org/json" "$tmp/android/database/sqlite" "$tmp/android/database" "$tmp/com/raisakitchen/management"
cat > "$tmp/org/json/JSONObject.java" <<'JAVA'
package org.json;import java.util.*; public class JSONObject {Map<String,Object> m=new HashMap<>();public JSONObject put(String k,Object v)throws JSONException{m.put(k,v);return this;}public String optString(String k){return optString(k,"");}public String optString(String k,String d){Object v=m.get(k);return v==null?d:v.toString();}public boolean optBoolean(String k){return optBoolean(k,false);}public boolean optBoolean(String k,boolean d){Object v=m.get(k);return v instanceof Boolean?(Boolean)v:d;}public long optLong(String k){return optLong(k,0);}public long optLong(String k,long d){Object v=m.get(k);return v instanceof Number?((Number)v).longValue():d;}public int optInt(String k,int d){return (int)optLong(k,d);}public int optInt(String k){return optInt(k,0);}public JSONArray optJSONArray(String k){return m.get(k) instanceof JSONArray?(JSONArray)m.get(k):null;}}
JAVA
cat > "$tmp/org/json/JSONArray.java" <<'JAVA'
package org.json;import java.util.*; public class JSONArray{List<Object> a=new ArrayList<>();public JSONArray put(Object o){a.add(o);return this;}public int length(){return a.size();}public JSONObject optJSONObject(int i){return i>=0&&i<a.size()&&a.get(i) instanceof JSONObject?(JSONObject)a.get(i):null;}public JSONObject getJSONObject(int i)throws JSONException{JSONObject o=optJSONObject(i);if(o==null)throw new JSONException();return o;}}
JAVA
printf '%s\n' 'package org.json; public class JSONException extends Exception {}' > "$tmp/org/json/JSONException.java"
printf '%s\n' 'package android.database; public interface Cursor extends AutoCloseable {boolean moveToNext(); String getString(int i);void close();}' > "$tmp/android/database/Cursor.java"
printf '%s\n' 'package android.database.sqlite; public class SQLiteDatabase {public android.database.Cursor rawQuery(String q,String[] args){return null;}}' > "$tmp/android/database/sqlite/SQLiteDatabase.java"
cat > "$tmp/com/raisakitchen/management/TestV112.java" <<'JAVA'
package com.raisakitchen.management;
import org.json.*;import android.database.sqlite.SQLiteDatabase;
class J {static JSONObject obj(Object...a){JSONObject j=new JSONObject();try{for(int i=0;i<a.length;i+=2)j.put((String)a[i],a[i+1]);}catch(Exception e){throw new RuntimeException(e);}return j;}static void check(boolean b,String m){if(!b)throw new IllegalArgumentException(m);}static JSONArray arr(JSONObject j,String k){JSONArray a=j.optJSONArray(k);return a==null?new JSONArray():a;}static JSONObject parse(String s){return obj();}static long now(){return 10000000;}}
class Engine {static boolean waiter(String r){return r.equals("WAITER");}static JSONObject branding(SQLiteDatabase d){return J.obj();}static class Session{String r,id;Session(String r,String id){this.r=r;this.id=id;}String role(){return r;}String id(){return id;}}}
class Store {static JSONObject row,permissions,display;static JSONObject entity(SQLiteDatabase d,String kind,String id){return kind.equals("setting")?display:permissions;}static JSONObject order(SQLiteDatabase d,String id){return row;}static void put(SQLiteDatabase d,String kind,String id,JSONObject v){display=v;}}
class BillEvents {static boolean recipient(String r){return RolePolicy.historyStaff(r);}static JSONObject list(SQLiteDatabase d,Engine.Session s){return J.obj();}}
class DisplayPin {static boolean valid(String s){return s.matches("[0-9]{6}");}static String generate(String s){return "123456";}static boolean matches(String s,String t){return s.equals(t);}}
public class TestV112{
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void expect(String role,String action,boolean wanted){boolean ok=true;try{Access.checkAction(null,new Engine.Session(role,"u"),J.obj("id","o"),action);}catch(IllegalArgumentException ex){ok=false;}check(ok==wanted,role+" "+action+" = "+ok);}
 static JSONObject order(String type,String status,String kitchen,String fulfillment,long ready){return J.obj("id","o","owner","u","type",type,"status",status,"kitchen",kitchen,"fulfillment",fulfillment,"readyAt",ready);}
 public static void main(String[] args)throws Exception{
  long t=10000000L;JSONObject cfg=J.obj("showDelivery",true,"deliveryMinutes",20);JSONObject o=order("DELIVERY","ACTIVE","READY","PENDING",t);
  check(OrderFlow.active(o)&&OrderFlow.kitchenVisible(o),"unpaid ready delivery retained");check(!OrderFlow.displayVisible(o,J.obj(),t),"delivery hidden default");check(OrderFlow.displayVisible(o,cfg,t+1199999),"before 20m");check(!OrderFlow.displayVisible(o,cfg,t+1200000),"at 20m");check(OrderFlow.kitchenVisible(o),"expiry must not change kitchen");
  o.put("status","PAID");check(OrderFlow.active(o)&&OrderFlow.kitchenVisible(o),"prepaid ready retained");o.put("fulfillment","DELIVERED");check(!OrderFlow.active(o)&&!OrderFlow.kitchenVisible(o)&&!OrderFlow.displayVisible(o,cfg,t),"settled delivery removed");
  o=order("PICKUP","PAID","READY","PENDING",t);check(OrderFlow.active(o)&&OrderFlow.kitchenVisible(o)&&OrderFlow.displayVisible(o,J.obj(),t+9999999),"pickup no timeout");o.put("fulfillment","COLLECTED");check(!OrderFlow.active(o),"paid collected hidden");
  for(String type:new String[]{"DINE_IN","PICKUP","DELIVERY"}){JSONObject closed=order(type,"CLOSED_UNPAID","QUEUED","PENDING",t);check(!OrderFlow.kitchenVisible(closed),"closed unpaid removed");closed.put("status","PAID");closed.put("kitchenClosed",true);check(!OrderFlow.kitchenVisible(closed),"paid after close remains removed");}check(!RolePolicy.ceiling("KITCHEN","KOT_REPRINT"),"kitchen no reprint");for(String role:new String[]{"ADMIN","MANAGER","CASHIER","WAITER","KITCHEN"})check(!RolePolicy.ceiling(role,"SERVED"),"served retired");
  o=order("DINE_IN","PAID","SERVED","PENDING",t);check(!OrderFlow.active(o),"paid dining hidden");
  o=order("DELIVERY","ACTIVE","READY","OUT_FOR_DELIVERY",0);o.put("activity",new JSONArray().put(J.obj("action","KITCHEN_READY","time",t)));o.put("updated",t+900000);check(!OrderFlow.displayVisible(o,cfg,t+1200000),"legacy ready time from audit not updated time");
  Store.display=J.obj("enabled",true,"code","123456","showDelivery",true,"deliveryMinutes",20);JSONObject changed=OrderFlow.change(null,J.obj("enabled",true,"rotate",true));check(changed.optBoolean("showDelivery")&&changed.optInt("deliveryMinutes")==20,"settings preserved on rotation");
  Store.row=order("DINE_IN","ACTIVE","READY","PENDING",t);check(RolePolicy.defaults("WAITER","TABLE_TRANSFER"),"transfer default");expect("WAITER","tableTransfer",true);expect("WAITER","pay",false);expect("WAITER","close",false);expect("WAITER","kotSearch",true);expect("WAITER","orderHistory",false);
  Store.permissions=J.obj("PAY",true,"CLOSE",true,"TABLE_TRANSFER",false,"DELIVERY",true);expect("WAITER","pay",true);expect("WAITER","close",true);expect("WAITER","tableTransfer",false);Store.row.put("type","DELIVERY");expect("WAITER","pay",true);Store.row.put("status","PAID");Store.row.put("fulfillment","DELIVERED");expect("WAITER","bill",false);expect("WAITER","receiptData",false);expect("WAITER","orderHistory",false);
  Store.permissions=null;expect("CASHIER","orderHistory",true);expect("CASHIER","fulfillment",true);expect("KITCHEN","pay",false);expect("KITCHEN","kotSearch",false);
  System.out.println("PASS: actual Java order visibility, 20-minute boundary, legacy ready timestamp, settings retention, role defaults, per-user overrides and restricted paid history (boundary doubles)");
 }
}
JAVA
javac -d "$tmp" "$tmp"/org/json/*.java "$tmp"/android/database/*.java "$tmp"/android/database/sqlite/*.java "$tmp"/com/raisakitchen/management/TestV112.java app/src/main/java/com/raisakitchen/management/{OrderFlow,Access,RolePolicy}.java
java -cp "$tmp" com.raisakitchen.management.TestV112
