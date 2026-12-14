package com.raisakitchen.management;
import org.json.*;import java.util.*;
public class KitchenRows151Test {
 static int n;static void check(boolean x){if(!x)throw new AssertionError("check "+(n+1));n++;}
 static boolean contains(List<ReceiptRows150.Row> rows,String x){return rows.stream().anyMatch(r->Arrays.stream(r.cells).anyMatch(c->c.contains(x)));}
 static long count(List<ReceiptRows150.Row> rows,String kind){return rows.stream().filter(r->r.kind.equals(kind)).count();}
 public static void main(String[] args)throws Exception {
  check(PrintStudio.kitchenDesign("Classic").equals("K1"));check(PrintStudio.kitchenDesign("Bold").equals("K1"));check(PrintStudio.kitchenDesign("Compact").equals("K3"));check(PrintStudio.kitchenDesign("K2").equals("K1"));
  JSONObject l=J.obj("name","চিকেন মান্দি — very long meal name","portion","Half","qty",3,"note","Less spicy","price",50000),o=J.obj("queue","0108","kotRevision",2,"type","DINE_IN","tableName","TABLE 05","biller","Rakib","items",new JSONArray().put(l));
  for(String design:new String[]{"K1","K3"})for(boolean first:new boolean[]{true,false})for(boolean notes:new boolean[]{true,false})for(String title:new String[]{"NEW ORDER","MODIFIED","CANCELLED ORDER","KOT - DUPLICATE COPY","TEST PRINT - NOT AN ORDER","ORDER UPDATE"}){
   JSONObject cfg=PrintStudio.profile(J.obj("style",design,"qtyLeft",first,"notes",notes,"fontScale",999,"threshold",10,"blocks",J.obj("payment",J.obj("visible",true),"total",J.obj("visible",true))),true);check(cfg.optInt("fontScale",0)==150);check(cfg.optInt("threshold",0)==100);check(!cfg.getJSONObject("blocks").getJSONObject("total").optBoolean("visible"));check(!cfg.getJSONObject("blocks").getJSONObject("payment").optBoolean("visible"));
   String action=title.equals("MODIFIED")?"QTY 2→3":title.startsWith("CANCELLED")?"CANCEL":title.equals("ORDER UPDATE")?"REMOVE 1":"ADD";JSONObject payload=J.obj("title",title,"order",o,"delta",new JSONArray().put(J.obj("action",action,"line",l)));List<ReceiptRows150.Row> rows=KitchenRows151.make(payload,cfg);check(contains(rows,"Half"));check(contains(rows,"TABLE 05"));check(contains(rows,"Rakib"));check(contains(rows,"Revision 2"));check(contains(rows,"Less spicy")==notes);check(!contains(rows,"500.00"));check(count(rows,design.equals("K1")?"kotItem":"kotCompact")==1);check(count(rows,"kotColumns")== (design.equals("K1")?1:0));
   ReceiptRows150.Row item=rows.stream().filter(x->x.kind.equals(design.equals("K1")?"kotItem":"kotCompact")).findFirst().orElseThrow();String qty=title.equals("ORDER UPDATE")?"1":"3";check(design.equals("K1")?item.cells[first?0:1].equals(qty):first?item.cells[0].startsWith(qty+" × "):item.cells[0].endsWith(" × "+qty));
   if(title.startsWith("CANCELLED")||title.contains("DUPLICATE")||title.startsWith("TEST")||title.equals("MODIFIED")||title.equals("ORDER UPDATE")){check(rows.get(0).kind.equals("kotWarning"));check(contains(rows,title.equals("MODIFIED")?"DO NOT REMAKE":title.equals("ORDER UPDATE")?"LISTED CHANGES":"DO NOT PREPARE"));}
  }
  JSONObject p=J.obj("title","ORDER UPDATE","order",o,"delta",new JSONArray());check(count(KitchenRows151.make(p,PrintStudio.profile(null,true)),"kotItem")==0);System.out.println("PASS: "+n+" kitchen migration, state warnings, row counts, quantities, notes, calibration and no-price assertions");
 }
}
