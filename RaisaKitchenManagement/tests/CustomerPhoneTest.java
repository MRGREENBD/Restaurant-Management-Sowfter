package com.raisakitchen.management;
public class CustomerPhoneTest {
 public static void main(String[] args){
  assert CustomerPhone.valid("01712345678");
  assert CustomerPhone.valid("০১৭১২৩৪৫৬৭৮");
  assert CustomerPhone.normalize("০১৭১২৩৪৫৬৭৮").equals("01712345678");
  for(String x:new String[]{"0171234567","017123456789","01712abc678","+8801712345678","01712 345678",""})assert !CustomerPhone.valid(x):x;
  assert CustomerPhone.legacy("+880 1712-345678").equals("01712345678");
  assert CustomerPhone.legacy("01712-345678").equals("01712345678");
  assert CustomerPhone.valid("36001234",8,8);
  assert !CustomerPhone.valid("3600123",8,8);
  assert CustomerPhone.valid("৩৬০০১২৩৪",8,10);
  assert CustomerPhone.validForOrder("PICKUP","",8,8);
  assert !CustomerPhone.validForOrder("DELIVERY","",8,8);
  assert CustomerPhone.international("36001234","973").equals("97336001234");
  assert CustomerPhone.international("01712345678","880").equals("8801712345678");
  assert CustomerPhone.international("123456789012345","973").isEmpty();
  System.out.println("PASS: exactly 11 digits, Bengali normalization and legacy phone matching");
 }
}
