package com.raisakitchen.management;
import org.json.*;
/** Print profiles are normalized before rendering; older queued snapshots migrate safely. */
final class StudioPrinter {
 static String biller(JSONObject o){String v=o.optString("biller",o.optString("waiter"));return v.isEmpty()?"Unknown (legacy)":v;}
 static byte[] render(JSONObject p,String role,int width)throws Exception{boolean k=role.equals("KITCHEN");JSONObject cfg=PrintStudio.profile(p.optJSONObject("printStudio"),k);return k?ReceiptLayout150.kitchen(p,width,cfg):ReceiptLayout150.thermal(p,width,cfg);}
}
