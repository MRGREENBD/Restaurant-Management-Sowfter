package com.raisakitchen.management;
import java.nio.charset.StandardCharsets;import java.security.MessageDigest;import java.util.Locale;
/** Pure validation for administrator-entered external endpoints. No URL, path or credentials. */
final class RemotePolicy {
 static final int INTERNAL_PORT=18765;
 static String host(String raw){String h=raw.trim().toLowerCase(Locale.ROOT);if(h.length()>253||h.isEmpty())throw new IllegalArgumentException("Enter public IPv4 or DDNS hostname");if(h.matches("[0-9.]+")){String[] a=h.split("\\.",-1);if(a.length!=4)throw new IllegalArgumentException("Invalid IPv4");for(String n:a)if(!n.matches("0|[1-9][0-9]{0,2}")||Integer.parseInt(n)>255)throw new IllegalArgumentException("Invalid IPv4");int x=Integer.parseInt(a[0]),y=Integer.parseInt(a[1]);if(x==0||x==10||x==127||x>=224||(x==169&&y==254)||(x==172&&y>=16&&y<=31)||(x==192&&y==168)||(x==100&&y>=64&&y<=127))throw new IllegalArgumentException("Enter a public IPv4, not LAN/CGNAT IP");}else{if(!h.contains("."))throw new IllegalArgumentException("Enter a fully qualified DDNS hostname");for(String n:h.split("\\.",-1))if(!n.matches("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"))throw new IllegalArgumentException("Invalid DDNS hostname");}return h;}
 static int port(int n){if(n<1024||n>65535||n==8765||n==8766)throw new IllegalArgumentException("Remote external port: 1024–65535 except 8765/8766");return n;}
 static boolean secret(String expected,String supplied){return expected!=null&&supplied!=null&&expected.matches("[0-9a-f]{64}")&&supplied.matches("[0-9a-f]{64}")&&MessageDigest.isEqual(expected.getBytes(StandardCharsets.US_ASCII),supplied.getBytes(StandardCharsets.US_ASCII));}
 static boolean fallback(String code){return java.util.Arrays.asList("WIFI_REQUIRED","TCP_FAILED","TCP_TIMEOUT","PIN_MISMATCH","TLS_TIMEOUT","TLS_PEER_CLOSED","TLS_FAILED","TLS_CERT_REJECTED","TLS_NEGOTIATION").contains(code);}
}
