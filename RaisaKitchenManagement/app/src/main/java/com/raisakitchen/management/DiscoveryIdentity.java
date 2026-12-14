package com.raisakitchen.management;
import java.net.InetAddress;
import java.util.Locale;
/** Pure helpers; first-pair code is a 64-bit prefix of the public certificate fingerprint. */
final class DiscoveryIdentity {
 static boolean matchesCode(String fingerprint,String code){if(fingerprint==null||code==null)return false;String p=fingerprint.toLowerCase(Locale.ROOT),c=code.replaceAll("[\\s-]", "").toLowerCase(Locale.ROOT);return p.matches("[0-9a-f]{64}")&&c.matches("[0-9a-f]{16}")&&p.startsWith(c);}
 static boolean sameSubnet(InetAddress local,InetAddress peer,int prefix){byte[] a=local.getAddress(),b=peer.getAddress();if(a.length!=4||b.length!=4||prefix<1||prefix>32)return false;for(int bit=0;bit<prefix;bit++){int mask=1<<(7-bit%8);if((a[bit/8]&mask)!=(b[bit/8]&mask))return false;}return true;}
 /** Bounded local /24 window; never probe an entire large subnet. */
 static java.util.List<InetAddress> localTargets(InetAddress local,int prefix)throws Exception{java.util.List<InetAddress> out=new java.util.ArrayList<>();if(!(local instanceof java.net.Inet4Address)||prefix<1||prefix>30)return out;byte[] a=local.getAddress();int first=prefix>24?((a[3]&255)&(256-(1<<(32-prefix)))):0;int last=prefix>24?first+(1<<(32-prefix))-1:255;for(int n=first+1;n<last;n++){byte[] b=a.clone();b[3]=(byte)n;InetAddress peer=InetAddress.getByAddress(b);if(!peer.equals(local)&&sameSubnet(local,peer,prefix))out.add(peer);}return out;}
 static InetAddress broadcast(InetAddress address,int prefix)throws Exception{byte[] bytes=address.getAddress();if(bytes.length!=4||prefix<1||prefix>30)return null;for(int bit=prefix;bit<32;bit++)bytes[bit/8]|=(byte)(1<<(7-bit%8));return InetAddress.getByAddress(bytes);}
}
