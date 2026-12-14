package com.raisakitchen.management;
import android.app.NotificationManager;
import android.content.Context;
import android.media.AudioAttributes;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.media.RingtoneManager;
import android.media.ToneGenerator;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.os.VibrationEffect;
import android.os.Vibrator;
/** Call-only sound. UI thread owns resources, heartbeat lease bounds stale ringing. */
final class CallSound177 {
 private final Context context; private final Handler h=new Handler(Looper.getMainLooper());
 private String key="",expired=""; private long started=0,seen=0; private boolean sound,vibrate; private String selected="system"; private int level=80; private MediaPlayer player; private ToneGenerator tone; private Vibrator vibrator;
 CallSound177(Context c){context=c;}
 void update(String id,String kind,boolean audio,boolean vibration,String choice,int volume){h.post(()->apply(id,kind,audio,vibration,choice,volume));}
 void stop(){h.post(this::clear);}
 void beep(){h.post(()->{if(!audible())return;try{ToneGenerator b=new ToneGenerator(AudioManager.STREAM_NOTIFICATION,55);b.startTone(ToneGenerator.TONE_PROP_BEEP,150);h.postDelayed(b::release,250);}catch(Exception ignored){}});}
 private boolean audible(){AudioManager a=context.getSystemService(AudioManager.class);NotificationManager n=context.getSystemService(NotificationManager.class);return a!=null&&a.getRingerMode()==AudioManager.RINGER_MODE_NORMAL&&(n==null||n.getCurrentInterruptionFilter()==NotificationManager.INTERRUPTION_FILTER_ALL||n.getCurrentInterruptionFilter()==NotificationManager.INTERRUPTION_FILTER_UNKNOWN);}
 private boolean canVibrate(){AudioManager a=context.getSystemService(AudioManager.class);NotificationManager n=context.getSystemService(NotificationManager.class);return a!=null&&a.getRingerMode()!=AudioManager.RINGER_MODE_SILENT&&(n==null||n.getCurrentInterruptionFilter()==NotificationManager.INTERRUPTION_FILTER_ALL||n.getCurrentInterruptionFilter()==NotificationManager.INTERRUPTION_FILTER_UNKNOWN);}
 private void apply(String id,String kind,boolean audio,boolean vibration,String choice,int volume){if(id==null||id.isEmpty()||!("in".equals(kind)||"out".equals(kind))){clear();return;}String next=id+":"+kind;if(next.equals(expired))return;long now=SystemClock.elapsedRealtime();if(next.equals(key)&&audio==sound&&vibration==vibrate&&selected.equals(choice)&&level==volume){seen=now;return;}clear();key=next;started=seen=now;sound=audio;vibrate=vibration;selected=choice;level=Math.max(0,Math.min(100,volume));try{if(audio&&level>0&&audible()){if("in".equals(kind)){player=new MediaPlayer();player.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_NOTIFICATION_RINGTONE).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build());int raw="premium".equals(choice)?R.raw.call_premium177:"classic".equals(choice)?R.raw.call_classic177:"soft".equals(choice)?R.raw.call_soft177:0;android.net.Uri uri=raw==0?RingtoneManager.getDefaultUri(RingtoneManager.TYPE_RINGTONE):android.net.Uri.parse("android.resource://"+context.getPackageName()+"/"+raw);player.setDataSource(context,uri);player.setVolume(level/100f,level/100f);player.setLooping(true);player.setOnPreparedListener(m->{if(player==m&&!key.isEmpty()&&audible())try{m.start();}catch(Exception ignored){}});player.setOnErrorListener((m,what,extra)->{if(player==m)releaseAudio();return true;});player.prepareAsync();}else{tone=new ToneGenerator(AudioManager.STREAM_VOICE_CALL,level);ringback.run();}}}catch(Exception e){releaseAudio();}try{if(vibration&&canVibrate()){vibrator=context.getSystemService(Vibrator.class);if(vibrator!=null&&vibrator.hasVibrator())vibrator.vibrate(VibrationEffect.createWaveform(new long[]{0,500,900},0));}}catch(Exception ignored){}h.postDelayed(watch,500);}
 private final Runnable ringback=new Runnable(){public void run(){if(tone==null||key.isEmpty())return;try{if(audible())tone.startTone(ToneGenerator.TONE_SUP_RINGTONE,1500);}catch(Exception ignored){}h.postDelayed(this,4000);}};
 private final Runnable watch=new Runnable(){public void run(){long now=SystemClock.elapsedRealtime();if(key.isEmpty())return;if(now-started>=30000){expired=key;clear();return;}if(now-seen>8000){clear();return;}if(!audible())releaseAudio();if(!canVibrate()&&vibrator!=null){vibrator.cancel();vibrator=null;}h.postDelayed(this,500);}};
 private void releaseAudio(){h.removeCallbacks(ringback);if(player!=null){try{player.release();}catch(Exception ignored){}player=null;}if(tone!=null){try{tone.release();}catch(Exception ignored){}tone=null;}}
 private void clear(){key="";h.removeCallbacks(watch);releaseAudio();if(vibrator!=null){try{vibrator.cancel();}catch(Exception ignored){}vibrator=null;}}
}
