package com.raisakitchen.management;
import java.net.InetAddress;
public class DiscoveryIdentityTest {
 public static void main(String[] args)throws Exception{String pin="0123456789abcdef"+"a".repeat(48);if(!DiscoveryIdentity.matchesCode(pin,"0123-4567-89AB-CDEF")||DiscoveryIdentity.matchesCode(pin,"0123-4567-89AB-CDEE")||DiscoveryIdentity.matchesCode(pin,"01234567")||DiscoveryIdentity.matchesCode("",null))throw new AssertionError("Pairing code");String[][] cases={{"192.168.1.40","24","192.168.1.255"},{"10.0.5.40","23","10.0.5.255"},{"10.0.4.40","23","10.0.5.255"},{"172.16.12.40","26","172.16.12.63"}};for(String[] c:cases)if(!DiscoveryIdentity.broadcast(InetAddress.getByName(c[0]),Integer.parseInt(c[1])).getHostAddress().equals(c[2]))throw new AssertionError("Broadcast");if(DiscoveryIdentity.broadcast(InetAddress.getByName("10.0.0.1"),31)!=null)throw new AssertionError("/31");System.out.println("PASS: first-pair code format and mismatch, IPv4 subnet broadcast math");}
}
