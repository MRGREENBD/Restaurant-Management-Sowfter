package com.raisakitchen.management;
/** Stable event receipt keys are independent of poll, session and reconnect. */
final class WorkflowAlertPolicy {
 static boolean once(String kind){return true;}
 static String key(String kind,String order,String event){return kind.length()+":"+kind+order.length()+":"+order+event;}
 static boolean due(Long last,long now,long repeatSeconds){return last==null;}
}
