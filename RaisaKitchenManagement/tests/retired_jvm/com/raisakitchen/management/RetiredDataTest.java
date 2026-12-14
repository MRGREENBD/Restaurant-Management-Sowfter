package com.raisakitchen.management;
import org.json.*;
public class RetiredDataTest {
 static int count=0;static void check(boolean b){if(!b)throw new AssertionError("check "+count);count++;}
 public static void main(String[] args)throws Exception{
  JSONObject item=new JSONObject().put("name","Water").put("qty",2).put("price",1000).put("stockLots134",new JSONArray().put(new JSONObject().put("cost",2)));
  JSONObject order=new JSONObject().put("id","o1").put("paid",2000).put("stockPrepared134",true).put("items",new JSONArray().put(item));
  JSONObject root=new JSONObject().put("ok",true).put("inventory",new JSONObject().put("enabled",true)).put("orders",new JSONArray().put(order));
  JSONObject copy=new JSONObject(root.toString());RetiredData.clean(copy);check(!copy.has("inventory"));JSONObject o=copy.getJSONArray("orders").getJSONObject(0);check(!o.has("stockPrepared134"));check(o.optLong("paid")==2000);JSONObject line=o.getJSONArray("items").getJSONObject(0);check(!line.has("stockLots134"));check(line.optLong("qty")==2&&line.optLong("price")==1000);check(root.has("inventory")&&item.has("stockLots134")&&order.has("stockPrepared134"));
  check(RetiredData.clean(copy)==copy);check(RetiredData.clean(null)==null);
  JSONObject old=new JSONObject().put("stockLots",1).put("stockPrepared",true).put("name","rice");RetiredData.clean(old);check(!old.has("stockLots")&&!old.has("stockPrepared")&&old.optString("name").equals("rice"));
  for(String a:new String[]{"inventoryAlerts","stockReport","stockHistory","stockSettings","stockPool","stockRule","stockMove","stockArchive"})check(RetiredData.removedAction(a));
  for(String a:new String[]{"state","order","pay","cancel","serviceTransfer","kotReprint","item","category","backup"})check(!RetiredData.removedAction(a));
  System.out.println("PASS: "+count+" retirement compatibility assertions (actual RetiredData, JSON boundary doubles)");
 }
}
