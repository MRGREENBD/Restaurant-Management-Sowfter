package com.raisakitchen.management;
import org.json.*;
import java.util.*;
/** Pure minor-unit reconciliation. Refunds made by a rider never become POS cash events. */
final class FinancialMath173 {
 static long add(long a,long b){return Math.addExact(a,b);}
 static boolean wasPaid(JSONObject o){return "PAID".equals(o.optString("status"))||"PAID".equals(o.optString("financialPreviousStatus173"));}
 static long reversedAt(JSONObject o){return o.optLong("financialCancelledAt173");}
 static boolean cancelled(JSONObject a){return a.optLong("financialCancelledAt173")>0;}
 static long netCollected(JSONObject a){return Math.subtractExact(a.optLong("collected",a.optLong("cod")),a.optLong("riderRefund173"));}
 static JSONObject plan(long total,JSONArray payments,JSONArray refunds,JSONObject a,boolean assigned){
  J.check(total>=0,"Invalid order amount");Map<String,Long> balances=new LinkedHashMap<>();Map<String,String> labels=new LinkedHashMap<>();long paid=0,refunded=0;
  for(int i=0;i<payments.length();i++){JSONObject p=payments.optJSONObject(i);J.check(p!=null,"Invalid payment");String m=J.req(p,"method",40);long n=J.number(p,"amount",0,Long.MAX_VALUE);J.check(n==0||!Arrays.asList("SPLIT","NOT_PAID","").contains(m),"Legacy payment method unknown; reconcile manually");paid=add(paid,n);balances.put(m,add(balances.getOrDefault(m,0L),n));labels.put(m,p.optString("methodName",m));}
  J.check(paid<=total,"Payment exceeds order; review manually");
  for(int i=0;i<refunds.length();i++){JSONObject p=refunds.optJSONObject(i);J.check(p!=null,"Invalid refund");String m=J.req(p,"method",40);long n=J.number(p,"amount",1,Long.MAX_VALUE),b=balances.getOrDefault(m,0L);J.check(n<=b,"Refund exceeds payment; review manually");balances.put(m,b-n);refunded=add(refunded,n);}
  long rider=0,settled=0,customer=total-paid;
  if(assigned&&a.optLong("completedAt")>0){long cod=a.optLong("cod"),col=a.optLong("collected",cod),adj=a.optLong("adjustment");settled=a.optLong("settled");J.check(cod>=0&&col>=0&&adj>=0&&settled>=0&&settled<=col&&col<=cod&&adj<=cod-col&&!cancelled(a)&&a.optLong("riderRefund173")==0,"Rider ledger mismatch; review manually");rider=col-settled;long shortDue=cod-col-adj;J.check(settled<=paid&&add(rider,shortDue)==customer,"Rider/order balance mismatch; review manually");customer=shortDue;}
  else J.check(!assigned||a.optLong("settled")==0&&a.optLong("collected")==0,"Unconfirmed rider ledger; review manually");
  JSONArray lines=new JSONArray();long pos=0;for(Map.Entry<String,Long> e:balances.entrySet())if(e.getValue()>0){pos=add(pos,e.getValue());lines.put(J.obj("method",e.getKey(),"methodName",labels.get(e.getKey()),"amount",e.getValue()));}
  J.check(add(pos,refunded)==paid,"Refund plan mismatch");return J.obj("refunds",lines,"posRefund",pos,"riderRefund",rider,"customerDue",customer,"paid",paid,"alreadyRefunded",refunded,"settled",settled);
 }
}
