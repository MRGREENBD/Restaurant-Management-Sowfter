package com.raisakitchen.management;
import org.json.JSONObject;
/** Order volume by creation day, with current payment status. Independent from settlement accounting. */
final class OrderCounts {
 long created,paid,unpaid,partial,cancelled,other,dining,pickup,delivery,otherType;
 void record(String type,String status,long paidAmount){created++;
  switch(type){case "DINE_IN":dining++;break;case "PICKUP":pickup++;break;case "DELIVERY":delivery++;break;default:otherType++;}
  switch(status){case "PAID":paid++;break;case "CANCELLED":cancelled++;break;case "ACTIVE":case "CLOSED_UNPAID":if(paidAmount>0)partial++;else unpaid++;break;default:other++;}
 }
 void add(OrderCounts o){created+=o.created;paid+=o.paid;unpaid+=o.unpaid;partial+=o.partial;cancelled+=o.cancelled;other+=o.other;dining+=o.dining;pickup+=o.pickup;delivery+=o.delivery;otherType+=o.otherType;}
 JSONObject json(){return J.obj("created",created,"paid",paid,"unpaid",unpaid,"partial",partial,"cancelled",cancelled,"other",other,"dining",dining,"pickup",pickup,"delivery",delivery,"otherType",otherType);}
}
