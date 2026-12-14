package com.raisakitchen.management;
import org.json.*;import java.util.*;
/** Upgrade compatibility only. No retired feature logic, storage writes or calculations. */
final class RetiredData {
 private static final Set<String> REMOVED=new HashSet<>(Arrays.asList("inventoryAlerts","stockReport","stockHistory","stockSettings","stockPool","stockRule","stockMove","stockArchive"));
 private static final String[] FIELDS={"stockLots134","stockPrepared134","stockLots","stockPrepared"};
 static boolean removedAction(String action){return REMOVED.contains(action);}
 static JSONObject clean(JSONObject o){if(o==null)return null;o.remove("inventory");strip(o);return o;}
 private static void strip(Object value){if(value instanceof JSONObject){JSONObject o=(JSONObject)value;for(String k:FIELDS)o.remove(k);for(Iterator<String> it=o.keys();it.hasNext();)strip(o.opt(it.next()));}else if(value instanceof JSONArray){JSONArray a=(JSONArray)value;for(int i=0;i<a.length();i++)strip(a.opt(i));}}
}
