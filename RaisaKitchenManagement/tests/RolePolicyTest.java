package com.raisakitchen.management;
public class RolePolicyTest {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  for(String k:new String[]{"PICKUP","DELIVERY","CLOSE","PAY","CANCEL","KITCHEN"}){check(RolePolicy.ceiling("WAITER",k));check(!RolePolicy.defaults("WAITER",k));}
  for(String k:new String[]{"REFUND","REPORTS","EXPENSES","HISTORY"})check(!RolePolicy.ceiling("WAITER",k));
  for(String k:new String[]{"DINING","CREATE","MODIFY","BILL_REQUEST","BILL_PRINT","PDF_SHARE","PDF_SAVE","PDF_PRINT"})check(RolePolicy.defaults("WAITER",k));
  for(String k:new String[]{"VIEW_OTHERS","MODIFY_OTHERS"}){check(RolePolicy.ceiling("WAITER",k));check(!RolePolicy.defaults("WAITER",k));}
  for(String role:new String[]{"ADMIN","MANAGER","CASHIER"})for(String k:new String[]{"CLOSE","PAY"})check(RolePolicy.defaults(role,k));
  check(!RolePolicy.ceiling("KITCHEN","CLOSE"));check(!RolePolicy.ceiling("CASHIER","REFUND"));check(!RolePolicy.ceiling("CASHIER","REPORTS"));check(RolePolicy.defaults("KITCHEN","KITCHEN"));
  System.out.println("PASS: role hard limits and default capabilities (actual Java policy)");
 }
}
