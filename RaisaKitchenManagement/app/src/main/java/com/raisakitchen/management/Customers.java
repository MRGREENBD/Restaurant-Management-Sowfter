package com.raisakitchen.management;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import org.json.*;
import java.util.*;

/** Bounded, permission-checked exact and prefix customer suggestions. */
final class Customers {
 static final int LIMIT=20;
 static final int SEARCH_LIMIT=3;
 static final String KIND="customer_addresses";
 static JSONObject lookup(SQLiteDatabase d,Engine.Session s,JSONObject q){
  String type=J.req(q,"type",20);
  J.check(!s.role().equals("KITCHEN")&&!s.role().equals("DRIVER")&&("DELIVERY".equals(type)||"PICKUP".equals(type)),"Customer lookup denied");
  Access.require(d,s,Access.typeKey(type));J.check(Access.has(d,s,"CREATE")||Access.has(d,s,"MODIFY"),"Customer lookup denied");
  String phone=CustomerPhone.normalize(J.req(q,"phone",30));J.check(phone.matches("[0-9]{3,15}"),"Enter 3 to 15 digits");
  JSONObject cfg=Store.entity(d,"setting","presentation");int min=cfg==null?11:cfg.optInt("phoneMin",11),max=cfg==null?11:cfg.optInt("phoneMax",11);JSONArray suggestions=CustomerPhone.valid(phone,min,max)?withPhone(collect(d,phone),phone,LIMIT):new JSONArray();if(phone.length()<max)suggestions=ranked164(d,phone,min,max,suggestions);suggestions=top173(suggestions);JSONObject first=suggestions.optJSONObject(0);
  return J.obj("ok",true,"found",first!=null,"name",first==null?"":first.optString("name"),"address",first==null?"":first.optString("address"),"suggestions",suggestions);
 }
 // One suggestion per normalized phone. Prefer newest non-empty address, then name, then phone-only.
 static int quality173(JSONObject r){return !r.optString("address").trim().isEmpty()||!r.optString("road").trim().isEmpty()||!r.optString("coordinates").trim().isEmpty()?2:!r.optString("name").trim().isEmpty()?1:0;}
 static boolean better173(JSONObject a,JSONObject b){return b==null||quality173(a)>quality173(b)||quality173(a)==quality173(b)&&a.optLong("updated")>b.optLong("updated");}
 static JSONArray top173(JSONArray rows){JSONArray out=new JSONArray();Map<String,JSONObject> best=new LinkedHashMap<>();for(int i=0;i<rows.length();i++){JSONObject r=rows.optJSONObject(i);if(r==null)continue;String phone=CustomerPhone.normalize(r.optString("phone"));if(CustomerPhone.stored(phone)&&better173(r,best.get(phone)))best.put(phone,r);}for(JSONObject r:best.values()){if(out.length()==SEARCH_LIMIT)break;out.put(r);}return out;}
 static JSONObject preferred173(Map<String,JSONObject> rows){JSONObject best=null;for(JSONObject r:rows.values())if(better173(r,best))best=r;return best;}
 static void prunePhoneOnly173(Map<String,JSONObject> rows){if(rows.values().stream().anyMatch(r->quality173(r)>0))rows.entrySet().removeIf(e->quality173(e.getValue())==0);}
 static JSONObject record(JSONObject o){
  String address=o.optString("address").trim(),road=o.optString("road").trim();
  if(!road.isEmpty())address="Road: "+road+(address.isEmpty()?"":", "+address);
  // Legacy combined address may exceed the editable field limit; retain as separate road when needed.
  if(address.length()>400)address=o.optString("address").trim();else road="";
  return J.obj("name",o.optString("name").trim(),"address",address,"road",road,"coordinates",o.optString("coordinates").trim(),"phoneInternational",o.optString("phoneInternational",CustomerPhone.legacyInternational(o.optString("phone"))),"updated",o.optLong("updated",o.optLong("created",0)));
 }
 static boolean meaningful(JSONObject o){return o!=null&&(o.optBoolean("phoneOnly")||!o.optString("name").trim().isEmpty()||!o.optString("address").trim().isEmpty()||!o.optString("road").trim().isEmpty()||!o.optString("coordinates").trim().isEmpty());}
 static String normalized(String v){return v.trim().replaceAll("\\s+"," ").toLowerCase(Locale.ROOT);}
 static String key(JSONObject o){String address=normalized(o.optString("address")),road=normalized(o.optString("road"));String full=road.isEmpty()?address:"road: "+road+(address.isEmpty()?"":", "+address);String coords=o.optString("coordinates").trim().replaceAll("\\s+","");return !full.isEmpty()?"ADDRESS\n"+full:!coords.isEmpty()?"GPS\n"+coords:"NAME\n"+normalized(o.optString("name"));}
 static void add(Map<String,JSONObject> m,JSONObject v){if(!meaningful(v))return;String k=key(v);JSONObject previous=m.get(k);if(previous==null||v.optLong("updated")>previous.optLong("updated"))m.put(k,v);}
 static JSONArray withPhone(JSONArray rows,String phone,int limit){JSONArray out=new JSONArray();for(int i=0;i<Math.min(rows.length(),limit);i++){JSONObject v=rows.optJSONObject(i);out.put(J.obj("phone",phone,"name",v.optString("name"),"address",v.optString("address"),"road",v.optString("road"),"coordinates",v.optString("coordinates"),"updated",v.optLong("updated"),"label",v.optString("label","Other")));}return out;}
 static Map<String,JSONObject> saved(SQLiteDatabase d,String phone){Map<String,JSONObject> found=new LinkedHashMap<>();JSONObject canonical=Store.entity(d,KIND,phone);load(found,canonical);if(canonical==null||!canonical.optBoolean("managed"))for(String type:new String[]{"DELIVERY","PICKUP"})add(found,Store.entity(d,"customer_"+type,phone));prunePhoneOnly173(found);return found;}
 static JSONArray prefix(SQLiteDatabase d,String prefix){
  // Indexed primary-key range, no order-history scan on every keystroke. Bound the candidate set.
  Set<String> phones=new LinkedHashSet<>();for(String kind:new String[]{KIND,"customer_DELIVERY","customer_PICKUP"})try(Cursor c=d.rawQuery("SELECT id FROM entities WHERE kind=? AND id>=? AND id<? ORDER BY id LIMIT 200",new String[]{kind,prefix,prefix+":"})){while(c.moveToNext()){String p=c.getString(0);if(CustomerPhone.stored(p)&&p.startsWith(prefix))phones.add(p);}}
  List<JSONArray> groups=new ArrayList<>();for(String p:phones){JSONArray rows=withPhone(sorted(saved(d,p)),p,3);if(rows.length()>0)groups.add(rows);}
  groups.sort(Comparator.<JSONArray>comparingLong(a->a.optJSONObject(0).optLong("updated")).reversed().thenComparing(a->a.optJSONObject(0).optString("phone")));
  JSONArray out=new JSONArray();for(int i=0;i<Math.min(groups.size(),10);i++){JSONArray a=groups.get(i);for(int j=0;j<a.length()&&out.length()<LIMIT;j++)out.put(a.optJSONObject(j));}return out;
 }
 /** Exact, prefix, then contiguous substring; newest saved address first within each phone. */
 static JSONArray ranked164(SQLiteDatabase d,String query,int min,int max,JSONArray exact){
  Set<String> phones=new LinkedHashSet<>();
  for(String kind:new String[]{KIND,"customer_DELIVERY","customer_PICKUP"}){
   try(Cursor c=d.rawQuery("SELECT id FROM entities WHERE kind=? AND id>=? AND id<? ORDER BY id LIMIT 200",new String[]{kind,query,query+":"})){while(c.moveToNext())phones.add(c.getString(0));}
   try(Cursor c=d.rawQuery("SELECT id FROM entities WHERE kind=? AND instr(id,?)>0 ORDER BY id LIMIT 200",new String[]{kind,query})){while(c.moveToNext())phones.add(c.getString(0));}
  }
  List<JSONObject> rows=new ArrayList<>();Set<String> seen=new HashSet<>();
  for(int i=0;i<exact.length();i++){JSONObject v=exact.optJSONObject(i);if(v!=null){rows.add(v);seen.add(v.optString("phone")+"\n"+key(v));}}
  for(String p:phones){if(!CustomerPhone.valid(p,min,max)||!p.contains(query))continue;JSONObject best=preferred173(saved(d,p));JSONArray a=best==null?new JSONArray():withPhone(new JSONArray().put(best),p,1);for(int j=0;j<a.length();j++){JSONObject v=a.optJSONObject(j);if(seen.add(p+"\n"+key(v)))rows.add(v);}}
  rows.sort(Comparator.<JSONObject>comparingInt(v->matchRank164(v.optString("phone"),query)).thenComparing(Comparator.comparingLong((JSONObject v)->v.optLong("updated")).reversed()).thenComparing(v->v.optString("phone")));
  JSONArray out=new JSONArray();for(JSONObject v:rows)out.put(v);return top173(out);
 }
 static int matchRank164(String phone,String query){return phone.equals(query)?0:phone.startsWith(query)?1:2;}
 static JSONArray sorted(Map<String,JSONObject> m){List<JSONObject> rows=new ArrayList<>(m.values());rows.sort(Comparator.comparingLong((JSONObject o)->o.optLong("updated")).reversed());JSONArray out=new JSONArray();for(JSONObject o:rows){if(out.length()==LIMIT)break;out.put(o);}return out;}
 static void load(Map<String,JSONObject> m,JSONObject saved){if(saved!=null){JSONArray rows=J.arr(saved,"rows");for(int i=0;i<Math.min(rows.length(),200);i++)add(m,rows.optJSONObject(i));}}
 static JSONArray collect(SQLiteDatabase d,String phone){
  Map<String,JSONObject> found=saved(d,phone);
  // Read legacy orders only when needed; cursor is streamed, results capped. Exact lookup only.
  JSONObject canonical=Store.entity(d,KIND,phone);if((canonical==null||!canonical.optBoolean("managed"))&&found.size()<LIMIT){try(Cursor c=d.rawQuery("SELECT data FROM orders WHERE table_id IS NULL AND status<>'CANCELLED' ORDER BY updated DESC,id DESC",null)){while(c.moveToNext()){JSONObject o=J.parse(c.getString(0));String type=o.optString("type");if((type.equals("DELIVERY")||type.equals("PICKUP"))&&phone.equals(CustomerPhone.legacy(o.optString("phone"))))add(found,record(o));if(found.size()>=LIMIT)break;}}}
  prunePhoneOnly173(found);return sorted(found);
 }
 static void writeManaged(SQLiteDatabase d,String phone,Map<String,JSONObject> rows,JSONArray removed,long revision,boolean deleted){prunePhoneOnly173(rows);JSONArray a=new JSONArray();for(JSONObject v:rows.values())a.put(v);long result=d.insertWithOnConflict("entities",null,Store.cv("kind",KIND,"id",phone,"data",J.obj("managed",true,"rows",a,"removed",removed,"revision",revision,"deleted",deleted)),SQLiteDatabase.CONFLICT_REPLACE);J.check(result!=-1,"Customer address save failed");}
 static void remember(SQLiteDatabase d,JSONObject o){
  String type=o.optString("type"),phone=CustomerPhone.normalize(o.optString("phone"));if(!CustomerPhone.stored(phone)||!(type.equals("DELIVERY")||type.equals("PICKUP")))return;
  JSONObject value=record(o);boolean phoneOnly=!meaningful(value);if(phoneOnly){if(!type.equals("DELIVERY")||!saved(d,phone).isEmpty())return;JSONObject book=Store.entity(d,KIND,phone);if(book!=null&&book.optBoolean("deleted"))return;}value=J.obj("phoneOnly",phoneOnly,"name",value.optString("name"),"address",value.optString("address"),"road",value.optString("road"),"coordinates",value.optString("coordinates"),"phoneInternational",value.optString("phoneInternational"),"updated",J.now());
  JSONObject canonical=Store.entity(d,KIND,phone);if(canonical!=null&&canonical.optBoolean("managed")){Map<String,JSONObject> managed=saved(d,phone);String k=key(value);JSONArray removed=J.arr(canonical,"removed");for(int i=0;i<removed.length();i++)if(k.equals(removed.optString(i)))return;if(canonical.optBoolean("deleted"))return;if(!managed.containsKey(k)&&managed.size()>=200)return;JSONObject previous=managed.get(k);if(previous!=null){value=J.obj("name",previous.optString("name"),"address",previous.optString("address"),"road",previous.optString("road"),"coordinates",previous.optString("coordinates"),"label",previous.optString("label","Other"),"phoneInternational",previous.optString("phoneInternational",value.optString("phoneInternational")),"updated",J.now());}managed.put(k,value);writeManaged(d,phone,managed,removed,canonical.optLong("revision")+1,false);return;}Map<String,JSONObject> rows=new LinkedHashMap<>();load(rows,canonical);for(String k:new String[]{"DELIVERY","PICKUP"})add(rows,Store.entity(d,"customer_"+k,phone));JSONObject prior=rows.get(key(value));if(type.equals("DELIVERY")&&prior!=null&&value.optString("name").isEmpty()&&!prior.optString("name").isEmpty()){try{value.put("name",prior.optString("name"));}catch(JSONException ex){throw new IllegalArgumentException(ex);}}add(rows,value);prunePhoneOnly173(rows);
  long result=d.insertWithOnConflict("entities",null,Store.cv("kind",KIND,"id",phone,"data",J.obj("rows",sorted(rows))),SQLiteDatabase.CONFLICT_REPLACE);J.check(result!=-1,"Customer address save failed");
  result=d.insertWithOnConflict("entities",null,Store.cv("kind","customer_"+type,"id",phone,"data",value),SQLiteDatabase.CONFLICT_REPLACE);J.check(result!=-1,"Customer save failed");
 }
}
