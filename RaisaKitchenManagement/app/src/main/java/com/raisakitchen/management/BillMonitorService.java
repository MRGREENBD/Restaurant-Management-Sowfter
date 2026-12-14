package com.raisakitchen.management;

import android.app.*;
import android.content.*;
import android.os.*;
import android.media.AudioAttributes;
import org.json.*;
import java.util.*;
import java.util.concurrent.*;

/** Native polling remains independent of the WebView and supports signed-out external displays. */
public final class BillMonitorService extends Service {
 static final int FOREGROUND_ID=23, BILL_ID=24;
 static volatile boolean ready165=false;
 private ScheduledExecutorService executor;
 private volatile boolean active;
 private String scope="",voiceShown174=""; private final CallSound177 callSound177=new CallSound177(this);
 private long lastRediscovery=0;
 private static final Object RECEIPT_LOCK=new Object();
 private RaisaApp app;
 private NotificationManager nm;
 private SharedPreferences ledger;
 @Override public IBinder onBind(Intent i){return null;}
 @Override public int onStartCommand(Intent i,int flags,int startId){
  app=(RaisaApp)getApplication();nm=getSystemService(NotificationManager.class);ledger=getSharedPreferences("alerts165_receipts",MODE_PRIVATE);
  nm.createNotificationChannel(new NotificationChannel("bill_monitor","RAISA background connection",NotificationManager.IMPORTANCE_LOW));
  boolean bn=app.prefs.getString("lang","bn").equals("bn");
  PendingIntent open=PendingIntent.getActivity(this,0,new Intent(this,MainActivity.class),PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
  startForeground(FOREGROUND_ID,new Notification.Builder(this,"bill_monitor").setSmallIcon(android.R.drawable.stat_notify_sync).setContentTitle("Raisa Kitchen Management Pro").setContentText(bn?"অর্ডারের আপডেট পর্যবেক্ষণ":"Listening for order updates").setOngoing(true).setContentIntent(open).build());
  if(!active){active=true;executor=Executors.newSingleThreadScheduledExecutor();executor.scheduleWithFixedDelay(this::tick,0,3,TimeUnit.SECONDS);}return START_STICKY;
 }
 private String hash(String value)throws Exception{return J.hex(java.security.MessageDigest.getInstance("SHA-256").digest(value.getBytes(java.nio.charset.StandardCharsets.UTF_8)));}
 private void clearAlerts(){if(nm==null)return;for(android.service.notification.StatusBarNotification n:nm.getActiveNotifications())if(n.getTag()!=null&&(n.getTag().startsWith("alert165:")||n.getTag().startsWith("bill:")||n.getTag().startsWith("chat176:")))nm.cancel(n.getTag(),n.getId());}
 private boolean permission(){return (Build.VERSION.SDK_INT<33||checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS)==android.content.pm.PackageManager.PERMISSION_GRANTED)&&nm.areNotificationsEnabled();}
 private void tick(){if(!active)return;try{
  JSONObject identity=SessionVault.load(app.prefs);String code=app.prefs.getString("displayCode","");boolean external=identity==null&&DisplayPin.valid(code)&&"CLIENT".equals(app.prefs.getString("mode",""));
  if(!external&&(identity==null||!OrderFlow.monitor(identity.optString("role")))){clearAlerts();stopSelf();return;}
  String token=external?"":identity.optString("token");String role=external?"EXTERNAL":identity.optString("role");String who=external?"external":identity.optString("user");String server=app.prefs.getString("pin","");String current=hash(server+"|"+who+"|"+role);boolean kitchenView=!"ADMIN".equals(role)&&MainActivity.kitchenView165;
  if(!scope.equals(current)){callSound177.stop();clearAlerts();nm.cancel("voice174",174);voiceShown174="";scope=current;}
  // Clear old kitchen notifications even when connected to an older host.
  if("ADMIN".equals(role))for(android.service.notification.StatusBarNotification n:nm.getActiveNotifications())if(n.getTag()!=null&&n.getTag().startsWith("alert165:")&&n.getNotification().getChannelId()!=null&&n.getNotification().getChannelId().startsWith("raisa165_KITCHEN_"))nm.cancel(n.getTag(),n.getId());
  JSONObject q=external?J.obj("action","customerDisplay","displayCode",code,"alerts165",true,"protocol",Wire.PROTOCOL):J.obj("action","alerts165","protocol",Wire.PROTOCOL,"token",token,"kitchenView",kitchenView);
  JSONObject r="HOST".equals(app.prefs.getString("mode",""))?app.engine.handle(q):callClient(q);
  if(!active)return;JSONObject latest=SessionVault.load(app.prefs);if(external?(latest!=null||!code.equals(app.prefs.getString("displayCode",""))):(latest==null||!token.equals(latest.optString("token"))))return;
  if(!r.optBoolean("ok")){callSound177.stop();ready165=false;if("Login required".equals(r.optString("error"))||"Display disabled or invalid code".equals(r.optString("error"))){clearAlerts();stopSelf();}return;}
  ready165=true;voiceAlert174(r.optJSONObject("voice174"));chatAlert176(r.optJSONObject("voice174"));long serverNow=r.optLong("serverTime",J.now()),localNow=J.now();String firstKey="init:"+scope;boolean initial=!ledger.contains(firstKey);JSONArray events=J.arr(r,"events");List<JSONObject> ordered=new ArrayList<>();for(int i=0;i<events.length();i++){JSONObject ev=events.optJSONObject(i);if(ev!=null)ordered.add(ev);}ordered.sort(Comparator.comparingInt(ev->"RIDER_ASSIGNED".equals(ev.optString("kind"))?0:1));Set<String> live=new HashSet<>();int posted=0;
  // Most recent first. Limit audible bursts; retain receipts for remaining events next poll.
  for(JSONObject ev:ordered){if(!active)return;String event=ev.optString("event"),kind=ev.optString("kind");if(event.isEmpty())continue;if(Alerts165.suppressForRole(role,ev)){nm.cancel("alert165:"+event,BILL_ID);continue;}String receipt="seen:"+scope+":"+event,tag="alert165:"+event;live.add(tag);JSONObject cfg=ev.optJSONObject("profile");if(cfg==null)continue;
   if(!cfg.optBoolean("enabled")){nm.cancel(tag,BILL_ID);if(!ledger.contains(receipt))ledger.edit().putLong(receipt,localNow).apply();continue;}
   if(ledger.contains(receipt))continue;
   boolean stale=AlertReceipt165.stale(initial,kind,serverNow,ev.optLong("time"));
   if(stale||!cfg.optBoolean("enabled")){nm.cancel(tag,BILL_ID);ledger.edit().putLong(receipt,localNow).apply();continue;}
   if(!permission()&&!MainActivity.alertVisible165())continue;
   if(posted>=1)continue;
   // Claim durably before any audible or visual side effect. Never retry an uncertain post.
   synchronized(RECEIPT_LOCK){
    if(!active||ledger.contains(receipt))continue;
    if(!ledger.edit().putLong(receipt,localNow).commit()){Logs.event("notification","WARN","ALERT_RECEIPT_WRITE_FAILED",null);continue;}
    if(post(ev,cfg,tag))posted++;
    else ledger.edit().remove(receipt).commit(); // No notification was attempted.
   }
  }
  if(initial)ledger.edit().putLong(firstKey,localNow).apply();
  // Do not expire delivery receipts: old active assignments can reappear after a long disconnect.

  for(android.service.notification.StatusBarNotification n:nm.getActiveNotifications())if(n.getTag()!=null&&n.getTag().startsWith("alert165:")&&!live.contains(n.getTag()))nm.cancel(n.getTag(),n.getId());
 }catch(Exception e){callSound177.stop();ready165=false;Logs.event("network","WARN","ALERT165_MONITOR_RETRY",e);}}
 private JSONObject callClient(JSONObject q)throws Exception{String host=app.prefs.getString("host",""),pin=app.prefs.getString("pin","");try{return RemoteAccess.call(this,app.prefs,host,pin,q);}catch(ConnectionIssue e){long now=SystemClock.elapsedRealtime();if(!ConnectionIssue.rediscover(e.code)||(lastRediscovery!=0&&now-lastRediscovery<30000))throw e;lastRediscovery=now;String candidate=Discovery.findPaired(this,pin,host);if(candidate==null||!active||!pin.equals(app.prefs.getString("pin","")))throw e;if(!app.prefs.edit().putString("host",candidate).commit())throw e;return RemoteAccess.call(this,app.prefs,candidate,pin,q);}}
 static String title(String kind,boolean bn){switch(kind){case "RIDER_SETTLED":return bn?"রাইডারের নগদ জমা গ্রহণ করা হয়েছে":"Rider cash settlement received";case "RIDER_ASSIGNED":return bn?"নতুন ডেলিভারি বরাদ্দ":"New delivery assigned";case "RIDER_MODIFIED":return bn?"ডেলিভারি অর্ডার পরিবর্তিত":"Delivery order modified";case "RIDER_CANCELLED":return bn?"ডেলিভারি বরাদ্দ বাতিল":"Delivery assignment cancelled";case "KITCHEN_NEW":return bn?"নতুন কিচেন অর্ডার":"New kitchen order";case "KITCHEN_MODIFIED":return bn?"কিচেন অর্ডার পরিবর্তিত":"Kitchen order modified";case "KITCHEN_CANCELLED":return bn?"কিচেন অর্ডার বাতিল":"Kitchen order cancelled";case "FOOD_READY":case "RIDER_READY":case "EXTERNAL_READY":return bn?"খাবার প্রস্তুত":"Food ready";case "EXTERNAL_NEW":return bn?"নতুন অর্ডার":"New order";case "MENU_UPDATED":return bn?"মেনু আপডেট":"Menu updated";case "PRICE_UPDATED":return bn?"মূল্য আপডেট":"Prices updated";case "OFFER_UPDATED":return bn?"অফার আপডেট":"Offer settings updated";case "PAYMENT_RECEIVED":return bn?"পেমেন্ট গ্রহণ করা হয়েছে":"Payment received";case "DELIVERY_COMPLETED":return bn?"ডেলিভারি সম্পন্ন":"Delivery completed";default:return bn?"নতুন বিলের অনুরোধ":"New bill request";}}
 private NotificationChannel channel(String group,boolean sound,boolean vibration,String tone){String id="raisa165_"+group+"_"+(sound?tone:"silent")+"_"+(vibration?"v":"n");NotificationChannel c=new NotificationChannel(id,"RAISA "+group+" · "+(sound?tone:"silent")+(vibration?" · vibrate":""),NotificationManager.IMPORTANCE_HIGH);c.enableVibration(vibration);if(vibration)c.setVibrationPattern(new long[]{0,200,100,200});c.setSound(sound?AlertAudio165.uri(this,tone):null,new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_NOTIFICATION).build());nm.createNotificationChannel(c);return nm.getNotificationChannel(id);}
 private boolean post(JSONObject ev,JSONObject cfg,String tag){boolean sound=cfg.optBoolean("sound"),vibration=cfg.optBoolean("vibration"),bn=app.prefs.getString("lang","bn").equals("bn");String group=ev.optString("group"),kind=ev.optString("kind"),tone=cfg.optString("tone","DOUBLE"),title=title(kind,bn),queue=ev.optString("queue");String text=queue.isEmpty()?title:(bn?"অর্ডার #":"Order #")+queue;
  if(!permission()){if(!MainActivity.alertVisible165())return false;MainActivity.deliverAlert165(title+(queue.isEmpty()?"":" · #"+queue),sound,tone,cfg.optInt("volume",80));return true;}
  NotificationChannel normal=channel(group,sound,vibration,tone);if(normal==null||normal.getImportance()==NotificationManager.IMPORTANCE_NONE){if(!MainActivity.alertVisible165())return false;MainActivity.deliverAlert165(title,false,tone,0);return true;}
  boolean foreground=MainActivity.alertVisible165();boolean localSound=foreground&&sound&&normal.getSound()!=null&&AlertAudio165.audible(this);NotificationChannel actual=localSound?channel(group,false,vibration,tone):normal;if(actual==null||actual.getImportance()==NotificationManager.IMPORTANCE_NONE||localSound&&actual.getSound()!=null){actual=normal;localSound=false;}
  Intent i=new Intent(this,MainActivity.class).setFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP).setData(android.net.Uri.parse("raisa://alert/"+android.net.Uri.encode(tag))).putExtra("billOrder",ev.optString("id"));PendingIntent pi=PendingIntent.getActivity(this,0,i,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
  Notification publicVersion=new Notification.Builder(this,actual.getId()).setSmallIcon(android.R.drawable.stat_notify_more).setContentTitle("RAISA Kitchen Pro").setContentText(bn?"নতুন আপডেট":"New update").build();
  nm.notify(tag,BILL_ID,new Notification.Builder(this,actual.getId()).setSmallIcon(android.R.drawable.stat_notify_more).setContentTitle(title).setContentText(text).setVisibility(Notification.VISIBILITY_PRIVATE).setPublicVersion(publicVersion).setCategory(Notification.CATEGORY_MESSAGE).setContentIntent(pi).setOnlyAlertOnce(true).setAutoCancel(true).build());
  if(localSound)MainActivity.playAlertSound169(tone,cfg.optInt("volume",80));return true; // System notification is the only visual alert.
 }
 private void chatAlert176(JSONObject voice){JSONObject feed=voice==null?null:voice.optJSONObject("messages176");Set<String> live=new HashSet<>();if(feed!=null&&feed.optBoolean("enabled")){JSONArray events=J.arr(feed,"events");boolean posted=false;for(int n=0;n<events.length();n++){JSONObject ev=events.optJSONObject(n);if(ev==null)continue;String id=ev.optString("id"),peer=ev.optString("peer"),tag="chat176:"+peer,key="message176:"+scope+":"+id;if(id.isEmpty()||peer.isEmpty())continue;live.add(tag);if(posted||ledger.contains(key)||!permission()||!feed.optBoolean("background")&&!MainActivity.alertVisible165())continue;boolean sound=feed.optBoolean("sound");NotificationChannel ch=channel("MESSAGES",sound,false,"SOFT");if(ch==null||ch.getImportance()==NotificationManager.IMPORTANCE_NONE)continue;Intent i=new Intent(this,MainActivity.class).setFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP).setData(android.net.Uri.parse("raisa://message/"+android.net.Uri.encode(peer))).putExtra("chatPeer176",peer);PendingIntent pi=PendingIntent.getActivity(this,176,i,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);boolean bn=app.prefs.getString("lang","bn").equals("bn");synchronized(RECEIPT_LOCK){if(ledger.contains(key)||!ledger.edit().putLong(key,J.now()).commit())continue;nm.notify(tag,176,new Notification.Builder(this,ch.getId()).setSmallIcon(android.R.drawable.stat_notify_more).setContentTitle("RAISA Connect").setContentText("voice".equals(ev.optString("kind"))?(bn?"নতুন ভয়েস নোট — খুলে দেখুন":"New voice note — open chat"):(bn?"নতুন মেসেজ — খুলে দেখুন":"New message — open chat")).setVisibility(Notification.VISIBILITY_PRIVATE).setCategory(Notification.CATEGORY_MESSAGE).setContentIntent(pi).setOnlyAlertOnce(false).setAutoCancel(true).build());posted=true;}}}for(android.service.notification.StatusBarNotification n:nm.getActiveNotifications())if(n.getTag()!=null&&n.getTag().startsWith("chat176:")&&!live.contains(n.getTag()))nm.cancel(n.getTag(),n.getId());}
 private void voiceAlert174(JSONObject voice){JSONObject call=voice==null?null:voice.optJSONObject("call"),cfg=voice==null?null:voice.optJSONObject("config");if(call==null||cfg==null||(!cfg.optBoolean("background")&&!MainActivity.alertVisible165())||!cfg.optBoolean("enabled")||!"RINGING".equals(call.optString("state"))||call.optBoolean("outgoing")){callSound177.stop();nm.cancel("voice174",174);return;}String id=call.optString("id");if(!MainActivity.alertVisible165()&&permission())callSound177.update(id,"in",cfg.optBoolean("ringtone"),cfg.optBoolean("vibration"),cfg.optString("ringTone177","system"),cfg.optInt("ringVolume177",80));else callSound177.stop();if(id.isEmpty()||!permission()||id.equals(voiceShown174))return;String key="voice174:"+scope+":"+id;if(ledger.contains(key))return;boolean sound=cfg.optBoolean("ringtone"),vibration=cfg.optBoolean("vibration");String channel="voice177_call_silent";NotificationChannel ch=new NotificationChannel(channel,"RAISA incoming calls",NotificationManager.IMPORTANCE_HIGH);ch.setSound(null,null);ch.enableVibration(false);nm.createNotificationChannel(ch);Intent i=new Intent(this,MainActivity.class).setFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);PendingIntent pi=PendingIntent.getActivity(this,174,i,PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);if(!ledger.edit().putLong(key,J.now()).commit())return;voiceShown174=id;nm.notify("voice174",174,new Notification.Builder(this,channel).setSmallIcon(android.R.drawable.sym_call_incoming).setContentTitle("RAISA Voice Connect").setContentText("Incoming internal call — open to answer").setCategory(Notification.CATEGORY_CALL).setVisibility(Notification.VISIBILITY_PRIVATE).setTimeoutAfter(30000).setContentIntent(pi).setAutoCancel(true).setOnlyAlertOnce(true).build());}
 @Override public void onDestroy(){callSound177.stop();if(nm!=null)nm.cancel("voice174",174);active=false;ready165=false;if(executor!=null)executor.shutdownNow();clearAlerts();super.onDestroy();}
}
