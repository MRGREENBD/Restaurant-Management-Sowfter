package com.raisakitchen.management;
import java.net.*;
import java.util.*;
public class DiscoveryFallbackTest {
 static InetAddress ip(String v)throws Exception{return InetAddress.getByName(v);}
 static void yes(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  List<InetAddress> a=DiscoveryIdentity.localTargets(ip("192.168.1.40"),24);
  yes(a.size()==253&&a.contains(ip("192.168.1.1"))&&a.contains(ip("192.168.1.254"))&&!a.contains(ip("192.168.1.40"))&&!a.contains(ip("192.168.1.255")));
  a=DiscoveryIdentity.localTargets(ip("10.0.5.80"),26);
  yes(a.size()==61&&a.contains(ip("10.0.5.65"))&&a.contains(ip("10.0.5.126"))&&!a.contains(ip("10.0.5.127"))&&!a.contains(ip("10.0.5.63")));
  yes(DiscoveryIdentity.localTargets(ip("10.0.5.80"),16).size()==253);
  yes(DiscoveryIdentity.localTargets(ip("10.0.5.80"),31).isEmpty());
  yes(DiscoveryIdentity.sameSubnet(ip("192.168.43.1"),ip("192.168.43.200"),24));
  yes(!DiscoveryIdentity.sameSubnet(ip("192.168.43.1"),ip("192.168.44.200"),24));
  yes(!DiscoveryIdentity.sameSubnet(ip("192.168.43.1"),ip("192.168.43.200"),0));
  System.out.println("PASS: bounded unicast fallback targets, subnet boundaries and tethering peer membership");
 }
}
