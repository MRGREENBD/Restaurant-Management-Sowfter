package com.raisakitchen.management;
import org.json.*;
/** Reject inconsistent v6 order metadata rather than restoring divergent SQL and JSON state. */
final class RestoreRows162 {
 static String optional(Object v){return v==null||v==JSONObject.NULL?"":String.valueOf(v);}
 static void order(JSONObject row)throws Exception{
  Object raw=row.opt("data");J.check(raw instanceof String,"Invalid backup order JSON");JSONObject order=J.parse((String)raw);
  for(String key:new String[]{"id","owner","status"})J.check(row.opt(key) instanceof String&&!row.optString(key).isEmpty()&&row.optString(key).equals(order.optString(key)),"Backup order metadata mismatch: "+key);
  J.check(J.number(row,"revision",0,Long.MAX_VALUE)==J.number(order,"revision",0,Long.MAX_VALUE),"Backup order revision mismatch");
  J.check(optional(row.opt("table_id")).equals(optional(order.opt("table"))),"Backup order table mismatch");
 }
}
