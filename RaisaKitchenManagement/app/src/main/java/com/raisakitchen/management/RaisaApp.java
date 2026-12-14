package com.raisakitchen.management;
import android.app.Application;import android.content.SharedPreferences;
public class RaisaApp extends Application {
 Store store; Engine engine; SharedPreferences prefs;
 @Override public void onCreate(){super.onCreate();Logs.init(this);Thread.UncaughtExceptionHandler old=Thread.getDefaultUncaughtExceptionHandler();Thread.setDefaultUncaughtExceptionHandler((t,e)->{Logs.event("crash","FATAL","UNCAUGHT",e);if(old!=null)old.uncaughtException(t,e);});prefs=getSharedPreferences("device",MODE_PRIVATE);store=new Store(this);engine=new Engine(store);clearRetiredAlerts();}
 private void clearRetiredAlerts(){try{android.app.NotificationManager n=getSystemService(android.app.NotificationManager.class);if(n==null)return;for(android.service.notification.StatusBarNotification item:n.getActiveNotifications())if(item.getTag()!=null&&item.getTag().startsWith("stock:"))n.cancel(item.getTag(),item.getId());n.deleteNotificationChannel("inventory_alerts");}catch(RuntimeException e){Logs.event("application","WARN","RETIRED_ALERT_CLEANUP_FAILED",e);}}
}
