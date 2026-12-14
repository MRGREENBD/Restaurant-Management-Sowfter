package com.raisakitchen.management;
/** All amounts are integer minor units; change is not a refund or sales revenue. */
final class PaymentMath {
 static String reference(String method,String ref){if("CASH".equals(method))return "";if("CARD".equals(method)&&ref.replaceAll("[ -]","").matches("[0-9]{13,19}"))throw new IllegalArgumentException("Use terminal transaction reference, not a card number");return ref;}
 static final long MAX_TENDER=2_000_000_000_000L;
 static long addTender(long accumulated,long next){if(accumulated<0||next<0||accumulated>MAX_TENDER||next>MAX_TENDER-accumulated)throw new IllegalArgumentException("Total customer tender exceeds supported amount");return accumulated+next;}
 static long change(String method,long amount,long tender){if(amount<0||tender<amount||tender>MAX_TENDER||(!"CASH".equals(method)&&tender!=amount))throw new IllegalArgumentException("Invalid customer tender: cash must cover payment; non-cash must match");return tender-amount;}
}
