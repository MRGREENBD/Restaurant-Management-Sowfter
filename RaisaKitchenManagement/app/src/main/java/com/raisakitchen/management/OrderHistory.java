package com.raisakitchen.management;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import org.json.*;
import java.time.*;
import java.time.temporal.ChronoUnit;
/** Filtered history and reversible archive metadata over authoritative orders; no duplicate financial data. */
final class OrderHistory {
 static JSONObject run(SQLiteDatabase db,Engine.Session s,JSONObject q)throws Exception{
  J.check(RolePolicy.historyStaff(s.role()),"Order history restricted");Access.require(db,s,"HISTORY");
  LocalDate today=LocalDate.now(SalesReport.ZONE),from,to;
  try{from=LocalDate.parse(q.optString("from",today.toString()));to=LocalDate.parse(q.optString("to",from.toString()));}catch(DateTimeException ex){throw new IllegalArgumentException("Invalid history date");}
  J.check(!to.isBefore(from)&&!to.isAfter(today)&&ChronoUnit.DAYS.between(from,to)<=365,"Choose up to 366 days, not in the future");
  long start=from.atStartOfDay(SalesReport.ZONE).toInstant().toEpochMilli(),end=to.plusDays(1).atStartOfDay(SalesReport.ZONE).toInstant().toEpochMilli();
  int page=Math.max(0,Math.min(1000000,q.optInt("historyPage",0))),size=50;long count=0;JSONArray rows=new JSONArray();
  String type=q.optString("type",""),status=q.optString("status","");
  String search=J.text(q,"query",120).toLowerCase(java.util.Locale.ROOT);boolean archived=q.optBoolean("archived"),export=q.optBoolean("export");
  java.util.Set<String> ids=new java.util.HashSet<>();JSONArray chosen=J.arr(q,"ids");J.check(chosen.length()<=50,"Select up to 50 orders");for(int i=0;i<chosen.length();i++)J.check(ids.add(chosen.optString(i)),"Duplicate selected order");
  if(export){String mode=q.optString("mode","save");J.check(java.util.Arrays.asList("save","print").contains(mode),"Invalid export mode");Access.require(db,s,"PDF_"+mode.toUpperCase(java.util.Locale.ROOT));}
  J.check(java.util.Arrays.asList("","DINE_IN","PICKUP","DELIVERY").contains(type),"Invalid type");J.check(java.util.Arrays.asList("","UNPAID","PARTIAL","PAID","CANCELLED").contains(status),"Invalid status");
  try(Cursor c=db.rawQuery("SELECT data FROM orders ORDER BY CASE WHEN status IN ('ACTIVE','CLOSED_UNPAID') THEN 0 WHEN status='PAID' THEN 1 ELSE 2 END,updated DESC,id ASC",null)){
   while(c.moveToNext()){JSONObject o=J.parse(c.getString(0));long created=o.optLong("created"),paidAt=o.optLong("paidAt");long adjusted=o.optLong("financialCancelledAt173");if(!((created>=start&&created<end)||(paidAt>=start&&paidAt<end)||(adjusted>=start&&adjusted<end)))continue;
    String t=o.optString("type"),st=o.optString("status");if(!java.util.Arrays.asList("DINE_IN","PICKUP","DELIVERY").contains(t)||!Access.canSee(db,s,o))continue;
    if(archived!=(o.optLong("historyArchivedAt")>0)||!ids.isEmpty()&&!ids.contains(o.optString("id")))continue;
    if(!search.isEmpty()&&!(o.optString("queue")+" "+o.optString("name")+" "+o.optString("phone")+" "+o.optString("tableName")+" "+o.optString("address")).toLowerCase(java.util.Locale.ROOT).contains(search))continue;
    if(!type.isEmpty()&&!type.equals(t))continue;if(!status.isEmpty()&&!(status.equals("UNPAID")?java.util.Arrays.asList("ACTIVE","CLOSED_UNPAID").contains(st)&&Engine.paid(o)==0:status.equals("PARTIAL")?java.util.Arrays.asList("ACTIVE","CLOSED_UNPAID").contains(st)&&Engine.paid(o)>0:status.equals(st)))continue;
    long pos=count++;if(!export&&(pos<(long)page*size||pos>=(long)(page+1)*size))continue;J.check(!export||count<=2000,"Export exceeds 2000 orders; narrow date range");
    JSONObject assignment=Store.entity(db,"driverAssignment",o.optString("id"));
    rows.put(J.obj("financialCancelledAt173",o.optLong("financialCancelledAt173"),"financialAdjustment173",o.optJSONObject("financialAdjustment173"),"driver",assignment==null?"":assignment.optString("driver"),"driverName",assignment==null?"":assignment.optString("driverName"),"id",o.optString("id"),"name",o.optString("name"),"phone",o.optString("phone"),"address",o.optString("address"),"fulfillment",o.optString("fulfillment"),"historyArchivedAt",o.optLong("historyArchivedAt"),"queue",o.optString("queue"),"queueDate",o.optString("queueDate"),"type",t,"status",st,"created",created,"paidAt",paidAt,"total",o.optLong("total"),"deliveryCharge",o.optLong("deliveryCharge"),"paid",Engine.paid(o),"refunded",o.optLong("refunded"),"currency",o.optString("currency","BHD"),"tableName",o.optString("tableName"),"waiter",o.optString("waiter"),"receiptMode",o.optString("receiptMode"),"receiptState",ReceiptRules.status(db,o),"items",o.optJSONArray("items"),"payments",o.optJSONArray("payments"),"refunds",o.optJSONArray("refunds"),"method",o.optString("method"),"activity",o.optJSONArray("activity"),"revision",o.optLong("revision"),"closedAt",o.optLong("closedAt"),"discount",o.optLong("discount"),"vat",o.optLong("vat")));
   }}
  if(export){J.check(ids.isEmpty()||count==ids.size(),"Selected orders changed; reload history");J.check(rows.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8).length<6*1024*1024,"Export too large; narrow date range");}
  return J.obj("ok",true,"from",from.toString(),"to",to.toString(),"history",rows,"historyCount",count,"historyPage",page,"historySize",size,"branding",Engine.branding(db));
 }
 static JSONObject archive(Engine engine,SQLiteDatabase db,Engine.Session s,JSONObject q)throws Exception{
  JSONObject cfg=Store.entity(db,"setting","financial173");boolean cashier="CASHIER".equals(s.role())&&cfg!=null&&cfg.optBoolean("cashierArchive")&&!cfg.optBoolean("requirePassword");J.check(java.util.Arrays.asList("ADMIN","MANAGER").contains(s.role())||cashier,"Archive not permitted");Access.require(db,s,"HISTORY");if(cashier)Access.require(db,s,"CLOSE");else Access.require(db,s,"HISTORY_ARCHIVE");J.check(cfg==null||cfg.optBoolean("remove"),"History archive disabled");
  boolean restore=q.optBoolean("restore");String reason=J.req(q,"reason",200);JSONArray ids=J.arr(q,"orders");J.check(ids.length()>0&&ids.length()<=50,"Select 1–50 orders");java.util.Set<String> seen=new java.util.HashSet<>();
  for(int i=0;i<ids.length();i++){JSONObject row=ids.getJSONObject(i);String id=J.req(row,"id",80);J.check(seen.add(id),"Duplicate selection");JSONObject o=Store.order(db,id);Access.orderAccess(db,s,o);J.check(o.optLong("revision")==row.optLong("revision",-1),"Order changed; refresh history");J.check(!OrderFlow.active(o),"Complete or cancel active orders first");J.check(!cashier||"CANCELLED".equals(o.optString("status")),"Cashier can archive cancelled orders only");J.check(restore==(o.optLong("historyArchivedAt")>0),"Archive status changed");if(restore)o.remove("historyArchivedAt");else o.put("historyArchivedAt",J.now());o.put("historyArchiveReason",reason);JSONArray events=J.arr(o,"historyArchiveEvents");events.put(J.obj("action",restore?"RESTORE":"ARCHIVE","actor",s.id(),"reason",reason,"time",J.now()));o.put("historyArchiveEvents",events);o.put("revision",o.optLong("revision")+1);Engine.activity(o,s,restore?"HISTORY_RESTORED":"HISTORY_ARCHIVED");engine.writeOrder(db,o);}
  return J.obj("ok",true,"count",ids.length());
 }
}
