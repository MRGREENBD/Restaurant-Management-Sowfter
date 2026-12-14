package com.raisakitchen.management;
import org.json.*;import java.util.*;
class Store{static JSONObject entity(android.database.sqlite.SQLiteDatabase d,String k,String id){return null;}}
class ReceiptPdf{static String date(long n,String c){return "sample date";}}
class StudioPrinter{static String biller(JSONObject o){return o.optString("biller");}}
class ServiceControls{static String label(JSONObject names,String type,boolean bn){return type;}}
public class ReceiptRows150Test {
 static int n;static void check(boolean b){if(!b)throw new AssertionError("check "+(n+1));n++;}
 static ReceiptRows150.Row row(List<ReceiptRows150.Row> rows,String kind){return rows.stream().filter(r->r.kind.equals(kind)).findFirst().orElseThrow();}
 static boolean has(List<ReceiptRows150.Row> rows,String... values){return rows.stream().anyMatch(r->Arrays.equals(r.cells,values));}
 public static void main(String[] args)throws Exception{
  for(String d:new String[]{"A","B","C","D","E"})check(PrintStudio.profile(J.obj("style",d),false).optString("style").equals(d));
  check(PrintStudio.receiptDesign("Premium").equals("A"));check(PrintStudio.receiptDesign("Compact").equals("B"));check(PrintStudio.receiptDesign("Luxury").equals("C"));check(PrintStudio.receiptDesign("Classic").equals("E"));check(PrintStudio.receiptDesign("invalid").equals("A"));
  JSONObject o=J.obj("currency","BDT","type","PICKUP","name","Sample","phone","01712345678","queue","0108","subtotal",165000,"discount",5000,"vat",8000,"deliveryCharge",2000,"total",170000,"items",new JSONArray().put(J.obj("name","চিকেন মান্দি","portion","Half","qty",2,"price",65000,"note","Less spicy")).put(J.obj("name","Biryani","qty",1,"price",25000)).put(J.obj("name","Drinks","qty",2,"price",5000)));
  JSONArray payments=new JSONArray().put(J.obj("method","CASH","amount",100000,"tendered",110000,"change",10000));
  for(String d:new String[]{"A","B","C","D","E"})for(boolean narrow:new boolean[]{true,false})for(boolean unit:new boolean[]{true,false})for(boolean qtyFirst:new boolean[]{true,false}){JSONObject p=PrintStudio.profile(J.obj("style",d,"unit",unit,"qtyLeft",qtyFirst),false);List<ReceiptRows150.Row> rows=ReceiptRows150.make(o,p,J.obj(),"SALES RECEIPT",narrow,100000,payments);check(has(rows,"Subtotal","1,650.00"));check(has(rows,"Discount","−50.00"));check(has(rows,"VAT","80.00"));check(has(rows,"Delivery charge","20.00"));check(has(rows,"TOTAL","1,700.00 BDT"));check(has(rows,"Due","700.00"));check(has(rows,"Change","100.00"));check(has(rows,"PARTIAL"));check(has(rows,"Total qty","5"));check(has(rows,"Note: Less spicy"));boolean table=!narrow&&(d.equals("A")||d.equals("D"));if(table){check(row(rows,"tableHead").cells.length==(unit?4:3));check(row(rows,"tableHead").cells[0].equals(qtyFirst?"Qty":"Item"));check(row(rows,"table").cells[unit?3:2].equals("1,300.00"));}else{check(row(rows,narrow?"miniItem":"item").cells[0].equals(qtyFirst?"2 × চিকেন মান্দি\nHalf":"চিকেন মান্দি\nHalf × 2"));check(row(rows,narrow?"miniAmount":"item").cells[1].equals("1,300.00"));}}
  check(ReceiptRows150.number(123456,"BHD").equals("123.456"));check(PrintStudio.profile(J.obj("style","A"),true).optString("style").equals("K1"));o.put("status","CANCELLED");o.put("refunded",10000);check(has(ReceiptRows150.make(o,PrintStudio.profile(null,false),null,"",false,100000,payments),"CANCELLED"));System.out.println("PASS: "+n+" receipt migration, layout, quantities, currency and accounting assertions (actual model; label/date boundary doubles)");
 }
}
