package com.raisakitchen.management;
import org.json.*;
/** Full replacement KOT; separate kitchen-only revision independent of payments. */
final class KotRevision {
 static long number(JSONObject o){return Math.max(1,o.optLong("kotRevision",1));}
 static JSONArray full(JSONObject o,String action)throws Exception{JSONArray a=new JSONArray(),items=J.arr(o,"items");for(int i=0;i<items.length();i++)a.put(J.obj("action",action,"line",items.getJSONObject(i)));return a;}
 static JSONArray modified(JSONObject old,JSONObject next,boolean indicators)throws Exception{JSONArray a=new JSONArray(),items=J.arr(next,"items");for(int i=0;i<items.length();i++){JSONObject b=items.getJSONObject(i),p=Engine.find(J.arr(old,"items"),b.optString("line"));String label=TransferRules.change(p!=null,p!=null&&p.optString("item").equals(b.optString("item"))&&p.optString("portion").equals(b.optString("portion")),p!=null&&p.optString("note").equals(b.optString("note")),p==null?0:p.optInt("qty"),b.optInt("qty"),indicators);a.put(J.obj("action",label,"line",b));}return a;}
}
