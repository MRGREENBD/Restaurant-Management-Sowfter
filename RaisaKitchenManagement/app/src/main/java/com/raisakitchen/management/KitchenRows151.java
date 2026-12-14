package com.raisakitchen.management;
import org.json.*;import java.util.*;
/** Kitchen-only rows. A modified KOT is the current full snapshot, not an extra order. */
final class KitchenRows151 {
 static List<ReceiptRows150.Row> make(JSONObject payload,JSONObject cfg)throws JSONException{
  JSONObject o=payload.getJSONObject("order"),brand=o.optJSONObject("branding"),kc=payload.optJSONObject("kotSettings");if(brand==null)brand=J.obj();if(kc==null)kc=J.obj();
  String title=payload.optString("title","NEW ORDER"),upper=title.toUpperCase(Locale.ROOT),style=PrintStudio.kitchenDesign(cfg.optString("style"));boolean compact=style.equals("K3"),cancel=upper.contains("CANCELLED"),modified=upper.contains("MODIFIED"),duplicate=upper.contains("DUPLICATE")||upper.contains("REPRINT"),test=upper.contains("TEST");
  JSONObject blocks=cfg.getJSONObject("blocks"),warning=J.obj("size",100,"align","center","bold",true);List<ReceiptRows150.Row> out=new ArrayList<>();
  String notice=test?"TEST ONLY - DO NOT PREPARE":cancel?"CANCEL PREVIOUS KOT - DO NOT PREPARE":duplicate?"DUPLICATE COPY - DO NOT PREPARE AGAIN":modified?"UPDATED FULL KOT - DO NOT REMAKE UNCHANGED ITEMS":upper.equals("ORDER UPDATE")?"ORDER UPDATE - APPLY LISTED CHANGES ONLY":"";
  if(!notice.isEmpty())ReceiptRows150.add(out,"warning","kotWarning",warning,notice);
  JSONArray arr=J.arr(payload,"delta");if(arr.length()==0&&(upper.equals("NEW ORDER")||duplicate||test)){arr=new JSONArray();JSONArray items=J.arr(o,"items");for(int i=0;i<items.length();i++)arr.put(J.obj("action","ITEM","line",items.getJSONObject(i)));}
  JSONArray order=cfg.getJSONArray("order");long qty=0;for(int i=0;i<J.arr(o,"items").length();i++)qty=Math.addExact(qty,J.arr(o,"items").getJSONObject(i).optLong("qty"));
  for(int i=0;i<order.length();i++){String id=order.optString(i);JSONObject b=blocks.getJSONObject(id);if(!b.optBoolean("visible"))continue;switch(id){
   case "shop":ReceiptRows150.add(out,id,"shop",b,PrintStudio.value(cfg,"shop",brand.optString("restaurant","Raisa Kitchen")));ReceiptRows150.add(out,id,"small",b,cfg.optString("tagline"));break;
   case "contact":if(cfg.optBoolean("showShopAddress"))ReceiptRows150.add(out,id,"small",b,PrintStudio.value(cfg,"address",brand.optString("address")));if(cfg.optBoolean("showShopPhone"))ReceiptRows150.add(out,id,"small",b,PrintStudio.value(cfg,"phone",brand.optString("phone")));break;
   case "heading":ReceiptRows150.add(out,id,"kotHeading",b,title+"\nKOT #"+o.optString("queue","—"));if(kc.optBoolean("revision",true))ReceiptRows150.add(out,id,"small",b,"Revision "+Math.max(1,o.optLong("kotRevision",1)));if((modified||cancel)&&!payload.optString("actorName").isEmpty())ReceiptRows150.add(out,id,"small",b,"Changed by: "+payload.optString("actorName"));break;
   case "service":ReceiptRows150.add(out,id,"plain",b,ServiceControls.label(o.optJSONObject("serviceNames"),o.optString("type"),false)+(o.optString("tableName").isEmpty()?"":" · "+o.optString("tableName")));break;
   case "date":ReceiptRows150.add(out,id,"small",b,ReceiptPdf.date(o.optLong("created"),o.optString("currency","BHD")));break;
   case "biller":ReceiptRows150.add(out,id,"plain",b,"Biller: "+StudioPrinter.biller(o));break;
   case "customer":if(!o.optString("type").equals("DINE_IN")){ReceiptRows150.add(out,id,"plain",b,o.optString("name"));ReceiptRows150.add(out,id,"small",b,o.optString("phone"));ReceiptRows150.add(out,id,"small",b,(o.optString("road")+" "+o.optString("address")).trim());}break;
   case "items":boolean first=cfg.optBoolean("qtyLeft");if(!compact)ReceiptRows150.add(out,id,"kotColumns",b,first?"Qty":"Item",first?"Item":"Qty");for(int n=0;n<arr.length();n++){JSONObject x=arr.getJSONObject(n),l=x.getJSONObject("line");String action=x.optString("action"),name=l.optString("name"),portion=l.optString("portion");long count=l.optLong("qty");if(action.matches("(ADD|REMOVE) [0-9]+"))count=Long.parseLong(action.substring(action.indexOf(' ')+1));String q=Long.toString(count);if(!portion.isEmpty())name+=compact?" · "+portion:"\n"+portion;
     if(!action.isEmpty()&&!Arrays.asList("ITEM","ADD","REPRINT").contains(action)||action.equals("ADD")&&!upper.equals("NEW ORDER"))ReceiptRows150.add(out,id,"kotAction",warning,action);
     if(compact)ReceiptRows150.add(out,id,"kotCompact",b,first?q+" × "+name:name+" × "+q);else ReceiptRows150.add(out,id,"kotItem",b,first?q:name,first?name:q);
     if(cfg.optBoolean("notes")&&!l.optString("note").isEmpty())ReceiptRows150.add(out,id,"kotNote",b,"Note: "+l.optString("note"));}
    break;
   case "summary":ReceiptRows150.add(out,id,"pair",b,cancel?"Cancelled qty":"Order qty",Long.toString(qty));break;
   case "footer":ReceiptRows150.add(out,id,"plain",b,PrintStudio.value(cfg,"footer","*** KITCHEN COPY ***"));break;
  }}return out;
 }
}
