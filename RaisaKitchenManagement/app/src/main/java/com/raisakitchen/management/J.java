package com.raisakitchen.management;
import org.json.*;
import java.util.*;
final class J {
 static JSONObject obj(Object... a){JSONObject j=new JSONObject();try{for(int i=0;i<a.length;i+=2)j.put((String)a[i],a[i+1]==null?JSONObject.NULL:a[i+1]);}catch(JSONException e){throw new IllegalArgumentException(e);}return j;}
 static JSONObject parse(String s){try{return new JSONObject(s);}catch(JSONException e){throw new IllegalArgumentException("Invalid JSON",e);}}
 static JSONArray arr(JSONObject j,String k){JSONArray a=j.optJSONArray(k);return a==null?new JSONArray():a;}
 static String text(JSONObject j,String k,int max){String s=j.optString(k,"").trim();if(s.length()>max)throw new IllegalArgumentException(k+" too long");return s;}
 static String req(JSONObject j,String k,int max){String s=text(j,k,max);if(s.isEmpty())throw new IllegalArgumentException(k+" required");return s;}
 static String id(){return UUID.randomUUID().toString();}
 static long now(){return System.currentTimeMillis();}
 static long number(JSONObject j,String k,long min,long max){Object o=j.opt(k);if(!(o instanceof Integer || o instanceof Long))throw new IllegalArgumentException(k+" must be integer");long n=((Number)o).longValue();if(n<min||n>max)throw new IllegalArgumentException(k+" out of range");return n;}
 static void check(boolean b,String s){if(!b)throw new IllegalArgumentException(s);}
 static String hex(byte[] data){StringBuilder b=new StringBuilder();for(byte x:data)b.append(String.format(Locale.ROOT,"%02x",x&255));return b.toString();}
}
