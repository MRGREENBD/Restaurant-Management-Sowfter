#!/usr/bin/env bash
# Compile the real Access and RolePolicy classes against tiny boundary doubles.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/org/json" "$tmp/android/database/sqlite" "$tmp/com/raisakitchen/management"
cat > "$tmp/org/json/JSONObject.java" <<'JAVA'
package org.json; import java.util.*; public class JSONObject {Map<String,Object> m=new HashMap<>(); public JSONObject put(String k,Object v)throws JSONException{m.put(k,v);return this;} public String optString(String k){return optString(k,"");}public String optString(String k,String d){Object v=m.get(k);return v==null?d:v.toString();}public boolean optBoolean(String k){return optBoolean(k,false);}public boolean optBoolean(String k,boolean d){Object v=m.get(k);return v instanceof Boolean?(Boolean)v:d;}}
JAVA
printf '%s\n' 'package org.json; public class JSONException extends Exception {}' > "$tmp/org/json/JSONException.java"
printf '%s\n' 'package android.database.sqlite; public class SQLiteDatabase {}' > "$tmp/android/database/sqlite/SQLiteDatabase.java"
cat > "$tmp/com/raisakitchen/management/TestHistoryAccess.java" <<'JAVA'
package com.raisakitchen.management;
import org.json.*;import android.database.sqlite.SQLiteDatabase;
class J {static JSONObject obj(){return new JSONObject();}static void check(boolean b,String m){if(!b)throw new IllegalArgumentException(m);}}
class Engine {static boolean waiter(String r){return r.equals("WAITER");} static class Session{String r;Session(String r){this.r=r;}String role(){return r;}String id(){return "u";}}}
class OrderFlow {static boolean active(JSONObject o){return java.util.Arrays.asList("ACTIVE","CLOSED_UNPAID").contains(o.optString("status"));}}
class Store {static JSONObject row,permissions;static JSONObject entity(SQLiteDatabase d,String kind,String id){return permissions;}static JSONObject order(SQLiteDatabase d,String id){return row;}}
public class TestHistoryAccess {
 static JSONObject q(String... args)throws Exception{JSONObject j=new JSONObject();for(int i=0;i<args.length;i+=2)j.put(args[i],args[i+1]);return j;}
 static void expect(String role,String action,boolean expected,JSONObject req){boolean ok=true;try{Access.checkAction(null,new Engine.Session(role),req,action);}catch(IllegalArgumentException e){ok=false;}if(ok!=expected)throw new AssertionError(role+" "+action+" allowed="+ok);}
 public static void main(String[] a)throws Exception{
  Store.row=q("id","o","type","DINE_IN","owner","u","status","PAID");
  for(String role:new String[]{"ADMIN","MANAGER","CASHIER","WAITER","KITCHEN"}){boolean staff=RolePolicy.historyStaff(role);expect(role,"orderHistory",staff,q());expect(role,"bill",staff,q("id","o"));for(String mode:new String[]{"print","share","save"})expect(role,"receiptData",staff,q("id","o","mode",mode));}
  Store.row.put("status","ACTIVE");expect("WAITER","bill",true,q("id","o"));expect("WAITER","receiptData",true,q("id","o","mode","share"));
  Store.row.put("type","DELIVERY");expect("WAITER","bill",false,q("id","o"));
  Store.permissions=new JSONObject().put("HISTORY",false);expect("CASHIER","orderHistory",false,q());
  Store.permissions=new JSONObject().put("BILL_PRINT",false);expect("MANAGER","bill",false,q("id","o"));
  System.out.println("PASS: actual server Access policy, paid receipt reprint and PDF denied to waiter/kitchen; active waiter bill allowed; individual permissions honored");
 }
}
JAVA
javac -d "$tmp" "$tmp"/org/json/*.java "$tmp/android/database/sqlite/SQLiteDatabase.java" "$tmp/com/raisakitchen/management/TestHistoryAccess.java" app/src/main/java/com/raisakitchen/management/{Access,RolePolicy}.java
java -cp "$tmp" com.raisakitchen.management.TestHistoryAccess
