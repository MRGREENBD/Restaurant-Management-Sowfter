package com.raisakitchen.management;
/** Legacy helper retained for source compatibility; delivery address is optional from 1.6.4. */
final class OrderInput162 {
 static void deliveryAddress(String type,String address){
  if(address!=null&&address.trim().length()>400)throw new IllegalArgumentException("Address too long");
 }
}
