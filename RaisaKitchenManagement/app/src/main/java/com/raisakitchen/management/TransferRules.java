package com.raisakitchen.management;
import java.util.Arrays;
/** Pure server policy, amounts in integer minor currency units. */
final class TransferRules {
 static boolean destination(String from,String to){return !from.equals(to)&&Arrays.asList("DINE_IN","PICKUP","DELIVERY").contains(from)&&Arrays.asList("DINE_IN","PICKUP","DELIVERY").contains(to);}
 static boolean transferable(String status,String from,String to,String fulfillment){if(!destination(from,to)||Arrays.asList("COLLECTED","DELIVERED","OUT_FOR_DELIVERY").contains(fulfillment))return false;return status.equals("ACTIVE")||status.equals("PAID")&&!from.equals("DINE_IN")&&!to.equals("DINE_IN");}
 static long total(long oldTotal,long oldFee,long fee){if(oldTotal<0||oldFee<0||oldFee>oldTotal||fee<0)throw new IllegalArgumentException("Invalid transfer totals");return Math.addExact(Math.subtractExact(oldTotal,oldFee),fee);}
 static boolean paymentAllowed(String status,long oldTotal,long nextTotal,long paid){if(paid<0||paid>oldTotal||paid>nextTotal)return false;return status.equals("PAID")?paid==oldTotal&&nextTotal==oldTotal:status.equals("ACTIVE")&&(paid==0||paid<nextTotal);}
 static String change(boolean exists,boolean sameItem,boolean sameNote,int oldQty,int nextQty,boolean indicators){if(!indicators)return "ITEM";if(!exists||!sameItem)return "NEW";if(!sameNote)return "NOTE CHANGED";if(oldQty!=nextQty)return "QTY "+oldQty+"→"+nextQty;return "UNCHANGED";}
}
