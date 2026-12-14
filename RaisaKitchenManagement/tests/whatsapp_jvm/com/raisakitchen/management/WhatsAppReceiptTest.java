package com.raisakitchen.management;
import org.json.*;import java.math.BigDecimal;
// Desktop boundary doubles for Android receipt rendering and payment calculation.
class ReceiptPdf {static String amount(long n,String c){return (c.equals("BDT")?"৳ ":"BHD ")+BigDecimal.valueOf(n,c.equals("BDT")?2:3).toPlainString();}}
class Engine {static long paid(JSONObject o){long sum=0;JSONArray a=J.arr(o,"payments");for(int i=0;i<a.length();i++)sum+=a.optJSONObject(i).optLong("amount");return sum;}}
class ServiceControls {static String label(JSONObject n,String t,boolean bn){return bn?"পিকআপ":"Pickup";}}
public class WhatsAppReceiptTest {
 static void check(boolean ok){if(!ok)throw new AssertionError();}
 public static void main(String[] args)throws Exception{JSONObject o=J.obj("branding",J.obj("restaurant","Test Shop"),"queue","125","queueDate","2026-12-13","type","PICKUP","currency","BDT","phone","01712345678","items",new JSONArray().put(J.obj("name","Chicken","portion","half","qty",2,"price",65000)),"subtotal",130000,"discount",10000,"vat",6000,"deliveryCharge",0,"total",126000,"payments",new JSONArray().put(J.obj("amount",50000)),"refunded",10000);String s=WhatsAppReceipt.text(o,"en");check(s.startsWith("Test Shop"));check(s.contains("Chicken · half × 2 — ৳ 1300.00"));check(s.contains("TOTAL: ৳ 1260.00"));check(s.contains("Paid: ৳ 500.00"));check(s.contains("Due: ৳ 760.00"));check(s.contains("Refunded: ৳ 100.00"));check(s.contains("Net collected: ৳ 400.00"));check(!s.contains("01712345678"));check(WhatsAppReceipt.text(o,"bn").contains("মোট বিল"));o.put("currency","BHD");check(WhatsAppReceipt.text(o,"en").contains("TOTAL: BHD 126.000"));System.out.println("PASS: 10 WhatsApp receipt text assertions (actual formatter, payment/render boundary doubles)");}
}
