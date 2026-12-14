package com.raisakitchen.management;

import android.content.Context;
import android.net.*;
import android.net.nsd.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import org.json.*;

/** Discovery supplies untrusted locators and fingerprint candidates, never authorization. */
final class Discovery {
 static final String TYPE="_raisa-pos._tcp.";
 static final int UDP_PORT=8766;
 static final String MAGIC="RAISA_DISCOVERY_V1";
 static NsdManager.RegistrationListener advertise(Context c)throws Exception {
  NsdManager n=c.getSystemService(NsdManager.class);NsdServiceInfo i=new NsdServiceInfo();
  i.setServiceName("Raisa Kitchen");i.setServiceType(TYPE);i.setPort(Wire.PORT);
  i.setAttribute("pin",Wire.hostPin());i.setAttribute("protocol",String.valueOf(Wire.PROTOCOL));
  NsdManager.RegistrationListener l=new NsdManager.RegistrationListener(){public void onRegistrationFailed(NsdServiceInfo s,int e){Logs.event("network","WARN","NSD_REGISTER_FAILED_"+e,null);}public void onUnregistrationFailed(NsdServiceInfo s,int e){}public void onServiceRegistered(NsdServiceInfo s){}public void onServiceUnregistered(NsdServiceInfo s){}};
  n.registerService(i,NsdManager.PROTOCOL_DNS_SD,l);return l;
 }
 static void stop(Context c,NsdManager.RegistrationListener l){if(l!=null)try{c.getSystemService(NsdManager.class).unregisterService(l);}catch(Exception ignored){}}
 static String attr(NsdServiceInfo i,String k){byte[] b=i.getAttributes().get(k);return b==null?"":new String(b,StandardCharsets.UTF_8);}
 static void add(Map<String,JSONObject> found,InetAddress ip,String name,String pin,int protocol){
  if(!(ip instanceof Inet4Address)||ip.isAnyLocalAddress()||ip.isLoopbackAddress()||ip.isMulticastAddress())return;
  String h=ip.getHostAddress();if(!pin.matches("[0-9a-fA-F]{64}"))pin="";
  if(found.size()>=30&&!found.containsKey(h))return;
  final String p=pin.toLowerCase(Locale.ROOT);
  found.compute(h,(key,old)->old!=null&&!old.optString("pin").isEmpty()&&p.isEmpty()?old:J.obj("host",h,"name",name,"pin",p,"protocol",protocol));
 }
 static void nsd(Context c,Map<String,JSONObject> found)throws Exception {
  NsdManager n=c.getSystemService(NsdManager.class);Set<String> seen=new HashSet<>();BlockingQueue<NsdServiceInfo> queue=new LinkedBlockingQueue<>(30);CountDownLatch stopped=new CountDownLatch(1);
  NsdManager.DiscoveryListener l=new NsdManager.DiscoveryListener(){public void onDiscoveryStarted(String t){}public void onDiscoveryStopped(String t){stopped.countDown();}public void onStartDiscoveryFailed(String t,int e){stopped.countDown();}public void onStopDiscoveryFailed(String t,int e){stopped.countDown();}public void onServiceLost(NsdServiceInfo s){}public void onServiceFound(NsdServiceInfo s){queue.offer(s);}};
  n.discoverServices(TYPE,NsdManager.PROTOCOL_DNS_SD,l);long end=android.os.SystemClock.elapsedRealtime()+5500;
  try{while(android.os.SystemClock.elapsedRealtime()<end&&stopped.getCount()>0&&!Thread.currentThread().isInterrupted()){
   NsdServiceInfo s=queue.poll(250,TimeUnit.MILLISECONDS);if(s==null||!seen.add(s.getServiceName()))continue;
   CountDownLatch done=new CountDownLatch(1);try{n.resolveService(s,new NsdManager.ResolveListener(){public void onResolveFailed(NsdServiceInfo i,int e){done.countDown();}public void onServiceResolved(NsdServiceInfo i){try{if(i.getPort()==Wire.PORT)add(found,i.getHost(),i.getServiceName(),attr(i,"pin"),parseProtocol(attr(i,"protocol")));}finally{done.countDown();}}});}catch(Exception e){continue;}
   if(!done.await(Math.max(1,end-android.os.SystemClock.elapsedRealtime()),TimeUnit.MILLISECONDS))break;
  }}finally{try{n.stopServiceDiscovery(l);}catch(Exception ignored){}}
 }
 static int parseProtocol(String p){try{return Integer.parseInt(p);}catch(Exception e){return 0;}}
 static InetAddress broadcast(LinkAddress a)throws Exception {
  return DiscoveryIdentity.broadcast(a.getAddress(),a.getPrefixLength());
 }
 static Network wifi(Context c){ConnectivityManager cm=c.getSystemService(ConnectivityManager.class);Network active=cm.getActiveNetwork(),fallback=null;for(Network n:cm.getAllNetworks()){NetworkCapabilities cap=cm.getNetworkCapabilities(n);if(cap!=null&&(cap.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)||cap.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET))&&!cap.hasTransport(NetworkCapabilities.TRANSPORT_VPN)){if(n.equals(active))return n;fallback=n;}}return fallback;}
 static void udp(Context c,Network network,Map<String,JSONObject> found,String expectedPin)throws Exception {
  ConnectivityManager cm=c.getSystemService(ConnectivityManager.class);LinkProperties lp=cm.getLinkProperties(network);if(lp==null)return;
  Set<InetAddress> targets=new LinkedHashSet<>(),fallback=new LinkedHashSet<>();
  for(LinkAddress a:lp.getLinkAddresses()){InetAddress b=broadcast(a);if(b!=null){targets.add(b);fallback.addAll(DiscoveryIdentity.localTargets(a.getAddress(),a.getPrefixLength()));}}
  if(targets.isEmpty())return;targets.add(InetAddress.getByName("255.255.255.255"));
  for(RouteInfo r:lp.getRoutes())if(r.hasGateway()&&r.getGateway() instanceof Inet4Address&&direct(c,r.getGateway()))targets.add(r.getGateway());
  Iterator<InetAddress> probe=fallback.iterator();int probes=0;
  String nonce=UUID.randomUUID().toString();byte[] request=(MAGIC+" "+nonce).getBytes(StandardCharsets.UTF_8);
  try(DatagramSocket s=new DatagramSocket(null)){s.bind(new InetSocketAddress(0));network.bindSocket(s);s.setBroadcast(true);s.setSoTimeout(250);long start=android.os.SystemClock.elapsedRealtime(),end=start+6500,next=0;
   while(android.os.SystemClock.elapsedRealtime()<end&&!Thread.currentThread().isInterrupted()){
    long now=android.os.SystemClock.elapsedRealtime();if(now>=next){for(InetAddress b:targets)try{s.send(new DatagramPacket(request,request.length,b,UDP_PORT));}catch(Exception ignored){}next=now+900;}
    // Unicast fallback when broadcast/mDNS is filtered. Send in small batches, only on this LAN.
    if(now-start>=1200&&found.values().stream().noneMatch(x->x.optInt("protocol")==Wire.PROTOCOL&&!x.optString("pin").isEmpty()&&(expectedPin.isEmpty()||expectedPin.equalsIgnoreCase(x.optString("pin")))))for(int i=0;i<32&&probes<254&&probe.hasNext();i++,probes++){InetAddress target=probe.next();try{s.send(new DatagramPacket(request,request.length,target,UDP_PORT));}catch(Exception ignored){}}
    byte[] buf=new byte[512];DatagramPacket p=new DatagramPacket(buf,buf.length);try{s.receive(p);}catch(SocketTimeoutException e){continue;}
    String[] parts=new String(buf,0,p.getLength(),StandardCharsets.UTF_8).split(" ");
    if(p.getPort()!=UDP_PORT||parts.length!=4||!MAGIC.equals(parts[0])||!nonce.equals(parts[1])||!parts[3].matches("[0-9a-fA-F]{64}")||!direct(c,p.getAddress()))continue;
    add(found,p.getAddress(),"Raisa Kitchen",parts[3],parseProtocol(parts[2]));
   }
  }
 }
 static boolean direct(Context c,InetAddress address){ConnectivityManager cm=c.getSystemService(ConnectivityManager.class);for(Network n:cm.getAllNetworks()){NetworkCapabilities cap=cm.getNetworkCapabilities(n);LinkProperties lp=cm.getLinkProperties(n);if(cap==null||lp==null||cap.hasTransport(NetworkCapabilities.TRANSPORT_VPN)||!(cap.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)||cap.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET)))continue;for(RouteInfo r:lp.getRoutes())if(!r.hasGateway()&&r.matches(address))return true;}
  // Android tethering interfaces may be absent from ConnectivityManager's Network list.
  // Restrict fallback to directly attached Wi-Fi/AP/Ethernet interfaces and IPv4 subnets.
  try{Enumeration<NetworkInterface> all=NetworkInterface.getNetworkInterfaces();while(all!=null&&all.hasMoreElements()){NetworkInterface nic=all.nextElement();if(!nic.isUp()||nic.isLoopback()||!lanInterface(nic.getName()))continue;for(InterfaceAddress a:nic.getInterfaceAddresses())if(DiscoveryIdentity.sameSubnet(a.getAddress(),address,a.getNetworkPrefixLength()))return true;}}catch(Exception ignored){}return false;}
 static boolean lanInterface(String name){return name!=null&&name.matches("(?i)(wlan|wifi|ap|softap|swlan|eth|en|bridge|br)[a-z0-9_.-]*");}
 static JSONObject scan(Context c)throws Exception {return scan(c,"");}
 static synchronized JSONObject scan(Context c,String expectedPin)throws Exception {
  Network network=wifi(c);if(network==null)throw new ConnectionIssue("WIFI_REQUIRED",null);
  android.net.wifi.WifiManager.MulticastLock multicast=null;try{android.net.wifi.WifiManager wm=(android.net.wifi.WifiManager)c.getApplicationContext().getSystemService(Context.WIFI_SERVICE);if(wm!=null){multicast=wm.createMulticastLock("raisa-discovery");multicast.setReferenceCounted(false);multicast.acquire();}}catch(Exception e){Logs.event("network","WARN","MULTICAST_LOCK_FAILED",e);}
  Map<String,JSONObject> found=new ConcurrentHashMap<>();ExecutorService pool=Executors.newFixedThreadPool(2);
  try{Future<?> a=pool.submit(()->{try{nsd(c,found);}catch(Exception e){Logs.event("network","WARN","NSD_SCAN_FAILED",e);}});Future<?> b=pool.submit(()->{try{udp(c,network,found,expectedPin);}catch(Exception e){Logs.event("network","WARN","UDP_SCAN_FAILED",e);}});try{a.get(7,TimeUnit.SECONDS);}catch(Exception e){a.cancel(true);}try{b.get(2,TimeUnit.SECONDS);}catch(Exception e){b.cancel(true);}}finally{pool.shutdownNow();if(multicast!=null&&multicast.isHeld())multicast.release();}
  JSONArray result=new JSONArray();ArrayList<String> keys=new ArrayList<>(found.keySet());Collections.sort(keys);for(String h:keys){if(direct(c,InetAddress.getByName(h)))result.put(found.get(h));}Logs.event("network","INFO","DISCOVERY_RESULTS_"+result.length(),null);return J.obj("ok",true,"protocol",Wire.PROTOCOL,"servers",result);
 }
 /** A changed address is accepted only after TLS verifies the previously stored full pin. */
 static String findPaired(Context c,String pin,String exclude)throws Exception{
  if(!pin.matches("[0-9a-fA-F]{64}"))return null;
  JSONArray list=J.arr(scan(c,pin),"servers");int attempts=0;
  for(int i=0;i<list.length()&&attempts<3;i++){JSONObject item=list.getJSONObject(i);String h=item.optString("host");if(h.equals(exclude)||!pin.equalsIgnoreCase(item.optString("pin"))||item.optInt("protocol")!=Wire.PROTOCOL)continue;attempts++;try{JSONObject r=Wire.call(c,h,pin,J.obj("action","health","protocol",Wire.PROTOCOL));if(r.optBoolean("ok")&&r.optInt("protocol")==Wire.PROTOCOL)return h;}catch(Exception ignored){}}
  return null;
 }
 /** Broadcast responder exposes only a public certificate fingerprint and protocol version. */
 static final class Responder implements AutoCloseable {
  final DatagramSocket socket;final Thread thread;
  Responder(Context c)throws Exception {
   String pin=Wire.hostPin();socket=new DatagramSocket(null);try{socket.setReuseAddress(true);socket.bind(new InetSocketAddress(UDP_PORT));}catch(Exception e){socket.close();throw e;}
   thread=new Thread(()->{while(!socket.isClosed()){try{byte[] buf=new byte[256];DatagramPacket p=new DatagramPacket(buf,buf.length);socket.receive(p);String[] parts=new String(buf,0,p.getLength(),StandardCharsets.UTF_8).split(" ");if(parts.length!=2||!MAGIC.equals(parts[0])||!parts[1].matches("[0-9a-fA-F-]{36}")||!direct(c,p.getAddress()))continue;byte[] out=(MAGIC+" "+parts[1]+" "+Wire.PROTOCOL+" "+pin).getBytes(StandardCharsets.UTF_8);socket.send(new DatagramPacket(out,out.length,p.getAddress(),p.getPort()));}catch(Exception e){if(!socket.isClosed())Logs.event("network","WARN","UDP_RESPONSE_FAILED",e);}}},"raisa-discovery");thread.start();
  }
  public void close(){socket.close();thread.interrupt();}
 }
}
