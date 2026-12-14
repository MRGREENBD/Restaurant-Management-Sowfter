package com.raisakitchen.management;
import android.content.Context;
import android.media.*;
import android.net.Uri;

final class AlertAudio165 {
 static Uri uri(Context c,String tone){String name;switch(tone){case "SOFT":name="alert_soft";break;case "DIGITAL":name="alert_digital";break;case "BELL":name="alert_bell";break;case "CLASSIC":name="alert_classic";break;default:name="alert_double";}
 return Uri.parse("android.resource://"+c.getPackageName()+"/raw/"+name);}
 static boolean audible(Context c){AudioManager a=c.getSystemService(AudioManager.class);android.app.NotificationManager n=c.getSystemService(android.app.NotificationManager.class);return a!=null&&a.getRingerMode()==AudioManager.RINGER_MODE_NORMAL&&a.getStreamVolume(AudioManager.STREAM_NOTIFICATION)>0&&n!=null&&n.getCurrentInterruptionFilter()==android.app.NotificationManager.INTERRUPTION_FILTER_ALL;}
 static MediaPlayer play(Context c,String tone,int volume){if(volume<=0||!audible(c))return null;MediaPlayer m=new MediaPlayer();try{m.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_NOTIFICATION).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build());m.setDataSource(c,uri(c,tone));float v=Math.max(0,Math.min(100,volume))/100f;m.setVolume(v,v);m.prepare();m.setOnCompletionListener(x->{try{x.release();}catch(Exception ignored){}});m.setOnErrorListener((x,w,e)->{try{x.release();}catch(Exception ignored){}return true;});m.start();return m;}catch(Exception ex){m.release();return null;}}
}
