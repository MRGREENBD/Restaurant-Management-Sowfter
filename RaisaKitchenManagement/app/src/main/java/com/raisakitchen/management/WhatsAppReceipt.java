package com.raisakitchen.management;
import org.json.*;
/** Read-only customer receipt from the authorized server snapshot. Never sends messages. */
final class WhatsAppReceipt {
 static String label(boolean bn,String en,String b){return bn?b:en;}
 static String text(JSONObject o,String lang)throws Exception{
  boolean bn="bn".equals(lang);String c=o.optString("currency","BDT");JSONObject brand=o.optJSONObject("branding");String shop=brand==null?"RAISA Kitchen":brand.optString("restaurant","RAISA Kitchen");StringBuilder b=new StringBuilder(shop).append('\n').append(label(bn,"Bill / Receipt #","বিল / রসিদ #")).append(o.optString("queue","—")).append(" · ").append(o.optString("queueDate")).append('\n').append(ServiceControls.label(o.optJSONObject("serviceNames"),o.optString("type"),bn)).append('\n');
  JSONArray items=J.arr(o,"items");for(int i=0;i<items.length();i++){JSONObject x=items.getJSONObject(i);long qty=x.optLong("qty");b.append(x.optString("name"));if(!x.optString("portion").isEmpty())b.append(" · ").append(x.optString("portion"));b.append(" × ").append(qty).append(" — ").append(ReceiptPdf.amount(Math.multiplyExact(qty,x.optLong("price")),c)).append('\n');}
  long total=o.optLong("total"),paid=Engine.paid(o),refund=o.optLong("refunded");line(b,label(bn,"Subtotal","উপমোট"),o.optLong("subtotal",total),c);if(o.optLong("discount")!=0)line(b,label(bn,"Discount","ছাড়"),o.optLong("discount"),c);if(o.optLong("vat")!=0)line(b,"VAT",o.optLong("vat"),c);if(o.optLong("deliveryCharge")!=0)line(b,label(bn,"Delivery charge","ডেলিভারি চার্জ"),o.optLong("deliveryCharge"),c);line(b,label(bn,"TOTAL","মোট বিল"),total,c);line(b,label(bn,"Paid","পরিশোধিত"),paid,c);if(refund>0){line(b,label(bn,"Refunded","ফেরত"),refund,c);line(b,label(bn,"Net collected","নিট আদায়"),paid-refund,c);}line(b,label(bn,"Due","বাকি"),Math.max(0,total-paid),c);return b.append(label(bn,"Thank you!","ধন্যবাদ!")).toString();
 }
 static void line(StringBuilder b,String label,long n,String c){b.append(label).append(": ").append(ReceiptPdf.amount(n,c)).append('\n');}
}
