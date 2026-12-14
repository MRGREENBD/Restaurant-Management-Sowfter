package com.raisakitchen.management;
import org.json.*;import java.util.*;
/** Variant labels are immutable on saved order lines; changes apply to new lines. */
final class Variants {
 static JSONArray legacy(JSONObject item){JSONArray a=new JSONArray();for(String k:new String[]{"quarter","half","full"})a.put(J.obj("name",k,"price",item.optLong(k),"enabled",true));return a;}
 static JSONArray of(JSONObject item){return item.has("variants")?J.arr(item,"variants"):legacy(item);}
 static JSONArray validate(JSONObject q){if(!q.has("variants")){JSONArray a=new JSONArray();for(String k:new String[]{"quarter","half","full"})a.put(J.obj("name",k,"price",J.number(q,k,0,100000000),"enabled",true));return a;}JSONArray src=J.arr(q,"variants"),out=new JSONArray();J.check(src.length()>0&&src.length()<=30,"1–30 sizes required");Set<String> seen=new HashSet<>();boolean any=false;for(int i=0;i<src.length();i++){JSONObject v=src.optJSONObject(i);J.check(v!=null,"Invalid size");String name=J.req(v,"name",60);J.check(name.chars().noneMatch(Character::isISOControl),"Invalid size name");J.check(seen.add(name.toLowerCase(Locale.ROOT)),"Duplicate size");boolean enabled=v.optBoolean("enabled",true);any|=enabled;out.put(J.obj("name",name,"price",J.number(v,"price",0,100000000),"enabled",enabled));}J.check(any||!q.optBoolean("available",true),"Enable at least one size or disable item");return out;}
 static long price(JSONObject item,String name){JSONArray a=of(item);for(int i=0;i<a.length();i++){JSONObject v=a.optJSONObject(i);if(v!=null&&name.equals(v.optString("name"))&&v.optBoolean("enabled",true))return v.optLong("price");}throw new IllegalArgumentException("Size unavailable; reload menu");}
 static String kind(JSONObject q){String t=q.optString("productType","FOOD");J.check(Arrays.asList("FOOD","DRINKS","SINGLE","CUSTOM").contains(t),"Invalid product type");return t;}
}
