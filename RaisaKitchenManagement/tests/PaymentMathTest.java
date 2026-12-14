package com.raisakitchen.management;
public class PaymentMathTest {
 static void check(boolean ok){if(!ok)throw new AssertionError();}
 static void reject(String m,long a,long t){try{PaymentMath.change(m,a,t);throw new AssertionError("accepted invalid tender");}catch(IllegalArgumentException expected){}}
 public static void main(String[] args){check(PaymentMath.change("CASH",45000,50000)==5000);check(PaymentMath.change("CASH",45000,45000)==0);check(PaymentMath.change("CASH",20000,50000)==30000);check(PaymentMath.change("BKASH",45000,45000)==0);check(PaymentMath.change("CARD",20000,20000)==0);check(PaymentMath.reference("CARD","TX123").equals("TX123"));try{PaymentMath.reference("CARD","1234 5678 9012 3456");throw new AssertionError("accepted card number");}catch(IllegalArgumentException expected){}reject("CARD",20000,30000);reject("CARD",20000,10000);reject("CASH",45000,40000);reject("BKASH",45000,50000);reject("CASH",-1,0);System.out.println("PASS: actual Java payment math, exact cash, change, partial cash, bKash and invalid amounts");}
}
