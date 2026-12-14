package com.raisakitchen.management;
final class CustomerPhone {
 static String normalize(String raw){StringBuilder b=new StringBuilder();for(char c:raw.trim().toCharArray()){if(c>='০'&&c<='৯')c=(char)('0'+c-'০');b.append(c);}return b.toString();}
 static boolean valid(String raw){return normalize(raw).matches("[0-9]{11}");}
 static boolean validForOrder(String type,String raw){return ("PICKUP".equals(type)&&normalize(raw).isEmpty())||valid(raw);}
 static boolean stored(String raw){return normalize(raw).matches("[0-9]{3,15}");}
 static boolean valid(String raw,int min,int max){String n=normalize(raw);return stored(n)&&n.length()>=min&&n.length()<=max;}
 static boolean validForOrder(String type,String raw,int min,int max){return ("PICKUP".equals(type)&&normalize(raw).isEmpty())||valid(raw,min,max);}
 static String international(String raw,String country){String n=normalize(raw);if(!stored(n)||!country.matches("[1-9][0-9]{0,2}"))return "";if(country.equals("880")&&n.startsWith("0"))n=n.substring(1);String v=country+n;return v.matches("[1-9][0-9]{2,14}")?v:"";}
 static String legacyInternational(String raw){String n=normalize(raw);return n.matches("01[0-9]{9}")?"880"+n.substring(1):"";}
 // Only for historical lookup: old app permitted formatted numbers and +880.
 static String legacy(String raw){String s=normalize(raw).replaceAll("[ +()-]", "");if(s.matches("880[0-9]{10}"))s="0"+s.substring(3);return stored(s)?s:"";}
}
