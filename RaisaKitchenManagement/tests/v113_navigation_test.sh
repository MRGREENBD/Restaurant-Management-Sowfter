#!/usr/bin/env bash
# Compile actual NavigationSettings with minimal Android/JSON boundary doubles.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/org/json" "$tmp/android/database/sqlite" "$tmp/com/raisakitchen/management"
cat > "$tmp/org/json/JSONObject.java" <<'JAVA'
package org.json;import java.util.*;public class JSONObject{Map<String,Object> m=new HashMap<>();public JSONObject put(String k,Object v){m.put(k,v);return this;}public Object opt(String k){return m.get(k);}public JSONArray optJSONArray(String k){return m.get(k) instanceof JSONArray?(JSONArray)m.get(k):null;}public JSONObject optJSONObject(String k){return m.get(k) instanceof JSONObject?(JSONObject)m.get(k):null;}public boolean optBoolean(String k){return optBoolean(k,false);}public boolean optBoolean(String k,boolean d){Object v=m.get(k);return v instanceof Boolean?(Boolean)v:d;}}
JAVA
printf '%s\n' 'package org.json; public class JSONException extends RuntimeException {}' > "$tmp/org/json/JSONException.java"
cat > "$tmp/org/json/JSONArray.java" <<'JAVA'
package org.json;import java.util.*;public class JSONArray{List<Object>a;public JSONArray(Collection<?> c){a=new ArrayList<>(c);}public int length(){return a.size();}public String optString(int i){Object v=a.get(i);return v==null?"":v.toString();}}
JAVA
printf '%s\n' 'package android.database.sqlite; public class SQLiteDatabase {}' > "$tmp/android/database/sqlite/SQLiteDatabase.java"
cat > "$tmp/com/raisakitchen/management/TestNav.java" <<'JAVA'
package com.raisakitchen.management;
import org.json.*;import java.util.*;import android.database.sqlite.SQLiteDatabase;
class J{static JSONObject obj(Object...a){JSONObject o=new JSONObject();for(int i=0;i<a.length;i+=2)o.put((String)a[i],a[i+1]);return o;}static void check(boolean v,String msg){if(!v)throw new IllegalArgumentException(msg);}static String req(JSONObject o,String k,int max){Object v=o.opt(k);check(v instanceof String&&((String)v).length()>0&&((String)v).length()<=max,k);return(String)v;}static long number(JSONObject o,String k,long min,long max){Object v=o.opt(k);check(v instanceof Integer||v instanceof Long,k);long n=((Number)v).longValue();check(n>=min&&n<=max,k);return n;}}
class Store{static JSONObject data;static JSONObject entity(SQLiteDatabase d,String k,String id){return data;}}
public class TestNav{static void check(boolean v){if(!v)throw new AssertionError();}static void rejects(JSONObject q){try{NavigationSettings.validate(q);}catch(IllegalArgumentException e){return;}throw new AssertionError("Accepted invalid layout");}public static void main(String[]args){JSONObject q=NavigationSettings.defaults();check(NavigationSettings.validate(q).opt("style").equals("GRID"));List<String> ids=new ArrayList<>(NavigationSettings.IDS);Collections.swap(ids,0,2);q.put("order",new JSONArray(ids)).put("position","BOTTOM").put("style","LINE").put("opening","pickup").put("columns",6).put("icons",false).put("size","LARGE");JSONObject saved=NavigationSettings.validate(q);check(saved.optJSONArray("order").optString(0).equals("delivery")&&!saved.optBoolean("icons"));Store.data=saved;check(NavigationSettings.get(null)==saved);rejects(NavigationSettings.defaults().put("columns",7));rejects(NavigationSettings.defaults().put("icons","true"));rejects(NavigationSettings.defaults().put("opening","new"));rejects(NavigationSettings.defaults().put("position","hidden"));ids.set(1,ids.get(0));rejects(NavigationSettings.defaults().put("order",new JSONArray(ids)));ids.set(1,"bogus");rejects(NavigationSettings.defaults().put("order",new JSONArray(ids)));System.out.println("PASS: actual NavigationSettings defaults, reorder, validation, bounds, duplicate/unknown rejection and persistence read (boundary doubles)");}}
JAVA
javac -d "$tmp" "$tmp"/org/json/*.java "$tmp"/android/database/sqlite/*.java "$tmp"/com/raisakitchen/management/TestNav.java app/src/main/java/com/raisakitchen/management/NavigationSettings.java
java -cp "$tmp" com.raisakitchen.management.TestNav
