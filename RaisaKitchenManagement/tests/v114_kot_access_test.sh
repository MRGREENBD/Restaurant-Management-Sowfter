#!/usr/bin/env bash
# Compile actual OrderFlow, Access and RolePolicy against minimal Android/JSON boundary doubles.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/org/json" "$tmp/android/database/sqlite" "$tmp/android/database" "$tmp/com/raisakitchen/management"
cat > "$tmp/org/json/JSONObject.java" <<'JAVA'
package org.json;import java.util.*; public class JSONObject {Map<String,Object> m=new HashMap<>();public Object opt(String k){return m.get(k);}public boolean has(String k){return m.containsKey(k);}public JSONObject put(String k,Object v)throws JSONException{m.put(k,v);return this;}public String optString(String k){return optString(k,"");}public String optString(String k,String d){Object v=m.get(k);return v==null?d:v.toString();}public boolean optBoolean(String k){return optBoolean(k,false);}public boolean optBoolean(String k,boolean d){Object v=m.get(k);return v instanceof Boolean?(Boolean)v:d;}public long optLong(String k){return optLong(k,0);}public long optLong(String k,long d){Object v=m.get(k);return v instanceof Number?((Number)v).longValue():d;}public int optInt(String k,int d){return (int)optLong(k,d);}public int optInt(String k){return optInt(k,0);}public JSONArray optJSONArray(String k){return m.get(k) instanceof JSONArray?(JSONArray)m.get(k):null;}}
JAVA
cat > "$tmp/org/json/JSONArray.java" <<'JAVA'
package org.json;import java.util.*; public class JSONArray{List<Object> a=new ArrayList<>();public JSONArray put(Object o){a.add(o);return this;}public int length(){return a.size();}public JSONObject optJSONObject(int i){return i>=0&&i<a.size()&&a.get(i) instanceof JSONObject?(JSONObject)a.get(i):null;}public JSONObject getJSONObject(int i)throws JSONException{JSONObject o=optJSONObject(i);if(o==null)throw new JSONException();return o;}}
JAVA
printf '%s\n' 'package org.json; public class JSONException extends Exception {}' > "$tmp/org/json/JSONException.java"
printf '%s\n' 'package android.database; public interface Cursor extends AutoCloseable {boolean moveToNext(); String getString(int i);void close();}' > "$tmp/android/database/Cursor.java"
printf '%s\n' 'package android.database.sqlite; public class SQLiteDatabase {public android.database.Cursor rawQuery(String q,String[] args){return null;}}' > "$tmp/android/database/sqlite/SQLiteDatabase.java"
cat > "$tmp/com/raisakitchen/management/TestV114.java" <<'JAVA'
package com.raisakitchen.management;
import org.json.*;import android.database.sqlite.SQLiteDatabase;
class J {static JSONObject obj(Object...a){JSONObject j=new JSONObject();try{for(int i=0;i<a.length;i+=2)j.put((String)a[i],a[i+1]);}catch(Exception e){throw new RuntimeException(e);}return j;}static void check(boolean b,String m){if(!b)throw new IllegalArgumentException(m);}static JSONArray arr(JSONObject j,String k){JSONArray a=j.optJSONArray(k);return a==null?new JSONArray():a;}static JSONObject parse(String s){return obj();}static long now(){return 10000000;}static String text(JSONObject o,String k,int n){return o.optString(k);}static String req(JSONObject o,String k,int n){String v=o.optString(k);check(!v.isEmpty()&&v.length()<=n,k);return v;}}
class Engine {static long paid(JSONObject o){return o.optLong("paid");}static boolean waiter(String r){return r.equals("WAITER");}static JSONObject branding(SQLiteDatabase d){return J.obj();}static class Session{String r,id;Session(String r,String id){this.r=r;this.id=id;}String role(){return r;}String id(){return id;}}}
class Store {static JSONObject row,permissions,display;static JSONObject entity(SQLiteDatabase d,String kind,String id){return kind.equals("setting")?display:permissions;}static JSONObject order(SQLiteDatabase d,String id){return row;}static void put(SQLiteDatabase d,String kind,String id,JSONObject v){display=v;}}
class ReceiptRules{static String status(SQLiteDatabase d,JSONObject o){return "SENT_UNCONFIRMED";}}
class SalesReport{static java.time.LocalDate day(long t){return java.time.LocalDate.of(2026,12,12);}}
class BillEvents {static boolean recipient(String r){return RolePolicy.historyStaff(r);}static JSONObject list(SQLiteDatabase d,Engine.Session s){return J.obj();}}
class DisplayPin {static boolean valid(String s){return s.matches("[0-9]{6}");}static String generate(String s){return "123456";}static boolean matches(String s,String t){return s.equals(t);}}
public class TestV114{
 static void check(boolean b,String m){if(!b)throw new AssertionError(m);}
 static void detail(String role,boolean wanted)throws Exception{boolean ok=true;JSONObject r=null;try{r=KotSearch.run(null,new Engine.Session(role,"u"),J.obj("orderId","o"));}catch(IllegalArgumentException ex){ok=false;}check(ok==wanted,role+" detail="+ok);if(ok){check(r.opt("order")==Store.row,"authoritative order returned");check(Store.row.optString("receiptState").equals("SENT_UNCONFIRMED"),"receipt status");}}
 public static void main(String[] args)throws Exception{
  Store.row=J.obj("id","o","type","DINE_IN","owner","other","status","ACTIVE","total",12300L,"revision",3L);
  for(String r:new String[]{"ADMIN","MANAGER","CASHIER"})detail(r,true);
  detail("WAITER",false);detail("KITCHEN",false);
  Store.permissions=J.obj("KOT_SEARCH",false);detail("CASHIER",false);
  Store.permissions=J.obj("DINING",false);detail("MANAGER",false);
  Store.permissions=null;Store.row.put("status","PAID");detail("CASHIER",true);detail("WAITER",false);
  Store.permissions=J.obj("HISTORY",false);detail("MANAGER",false);
  Store.permissions=null;Store.row=null;detail("ADMIN",false);
  System.out.println("PASS: real KotSearch detail, direct order lookup, staff-only role checks, revoked search/service/history permission and missing order (boundary doubles)");
 }
}
JAVA
javac -d "$tmp" "$tmp"/org/json/*.java "$tmp"/android/database/*.java "$tmp"/android/database/sqlite/*.java "$tmp"/com/raisakitchen/management/TestV114.java app/src/main/java/com/raisakitchen/management/{KotSearch,OrderFlow,Access,RolePolicy}.java
java -cp "$tmp" com.raisakitchen.management.TestV114
