package com.raisakitchen.management;
import android.content.Context;
import android.media.*;
import android.os.Build;
import org.json.JSONArray;
/** Actual communication route selection, only reports supported outputs. */
final class VoiceAudio174 {
 private final Context context; private boolean active=false; private int oldMode=AudioManager.MODE_NORMAL; private boolean oldSpeaker;
 VoiceAudio174(Context c){context=c;}
 boolean isActive(){return active;}
 private AudioManager manager(){return context.getSystemService(AudioManager.class);}
 private static String name(int type){switch(type){case AudioDeviceInfo.TYPE_BUILTIN_EARPIECE:return "Earpiece";case AudioDeviceInfo.TYPE_BUILTIN_SPEAKER:return "Speaker";case AudioDeviceInfo.TYPE_WIRED_HEADSET:case AudioDeviceInfo.TYPE_WIRED_HEADPHONES:case AudioDeviceInfo.TYPE_USB_HEADSET:return "Headphones";case AudioDeviceInfo.TYPE_BLUETOOTH_SCO:case AudioDeviceInfo.TYPE_BLE_HEADSET:return "Bluetooth";default:return "";}}
 JSONArray routes(){JSONArray out=new JSONArray();AudioManager a=manager();if(a==null)return out;java.util.LinkedHashSet<String> seen=new java.util.LinkedHashSet<>();try{if(Build.VERSION.SDK_INT>=31){for(AudioDeviceInfo d:a.getAvailableCommunicationDevices()){String n=name(d.getType());if(!n.isEmpty())seen.add(n);}}else{seen.add("Earpiece");seen.add("Speaker");for(AudioDeviceInfo d:a.getDevices(AudioManager.GET_DEVICES_OUTPUTS))if(name(d.getType()).equals("Headphones"))seen.add("Headphones");}}catch(Exception ignored){seen.add("Speaker");seen.add("Earpiece");}for(String n:seen)out.put(n);return out;}
 String route(String want){AudioManager a=manager();if(a==null)return "Unavailable";try{if(!active){oldMode=a.getMode();oldSpeaker=a.isSpeakerphoneOn();active=true;}a.setMode(AudioManager.MODE_IN_COMMUNICATION);if(Build.VERSION.SDK_INT>=31){for(AudioDeviceInfo d:a.getAvailableCommunicationDevices())if(name(d.getType()).equals(want)&&a.setCommunicationDevice(d))return want;AudioDeviceInfo d=a.getCommunicationDevice();return d==null?"Automatic":name(d.getType());}if(want.equals("Speaker")||want.equals("Earpiece")||want.equals("Headphones")){a.setSpeakerphoneOn(want.equals("Speaker"));return a.isSpeakerphoneOn()?"Speaker":want.equals("Headphones")?"Headphones":"Earpiece";}return "Automatic";}catch(Exception e){return "Unavailable";}}
 void stop(){if(!active)return;AudioManager a=manager();active=false;if(a==null)return;try{if(Build.VERSION.SDK_INT>=31)a.clearCommunicationDevice();a.setSpeakerphoneOn(oldSpeaker);a.setMode(oldMode);}catch(Exception ignored){}}
}
