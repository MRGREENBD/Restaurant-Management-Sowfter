package com.raisakitchen.management;
/** First-connect baseline and persistent delivery receipt rules. */
final class AlertReceipt165 {
 static boolean stale(boolean initial,String kind,long now,long eventTime){return initial&&!"RIDER_ASSIGNED".equals(kind)&&!"BILL".equals(kind)&&now-eventTime>120000L;}
 static boolean due(long last,long now,long repeatSeconds){return last<=0; /* Every event, including BILL, is delivered at most once. */}
}
