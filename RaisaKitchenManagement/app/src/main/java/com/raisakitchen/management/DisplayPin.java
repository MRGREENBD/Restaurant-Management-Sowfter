package com.raisakitchen.management;
import java.security.SecureRandom;
import java.security.MessageDigest;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.LinkedHashMap;
final class DisplayPin {
 private static final SecureRandom RANDOM=new SecureRandom();
 static boolean valid(String s){return s!=null&&s.matches("[0-9]{6}");}
 static String generate(String previous){String pin;do{pin=String.format(Locale.ROOT,"%06d",RANDOM.nextInt(1000000));}while(pin.equals(previous));return pin;}
 static boolean matches(String actual,String expected){return valid(actual)&&valid(expected)&&MessageDigest.isEqual(actual.getBytes(StandardCharsets.US_ASCII),expected.getBytes(StandardCharsets.US_ASCII));}
 static final class Attempts {
  private final LinkedHashMap<String,long[]> attempts=new LinkedHashMap<>();
  synchronized boolean allowed(String peer,long now){long[] a=attempts.get(peer);if(a==null)return true;if(now-a[1]>=60000){attempts.remove(peer);return true;}return a[0]<5;}
  synchronized void failed(String peer,long now){long[] a=attempts.get(peer);if(a==null||now-a[1]>=60000){if(attempts.size()>=256)attempts.remove(attempts.keySet().iterator().next());a=new long[]{0,now};attempts.put(peer,a);}a[0]++;}
  synchronized void success(String peer){attempts.remove(peer);}
 }
}
