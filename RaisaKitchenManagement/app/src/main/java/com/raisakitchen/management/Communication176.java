package com.raisakitchen.management;

import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import org.json.*;
import java.util.*;

/** Private, authenticated text conversations. All mutations run under Engine's lock. */
final class Communication176 {
 static final String[] KEYS={"messages","staffAdmin","staffManager","staffCashier","staffPeers","quickMessages","messageSound","messageHistory","readStatus"};
 static final int MAX_MESSAGES=1000, PAGE=40, MAX_AUDIO=256*1024, MAX_AUDIO_TOTAL=12*1024*1024;
 // Audio lives in separate, bounded entities: thread paging never includes media bytes.
 static String audioMime(JSONObject q){String mime=J.req(q,"mime",30);J.check(Arrays.asList("audio/webm","audio/ogg","audio/mp4").contains(mime),"Unsupported audio format");return mime;}
 static String audioData(JSONObject q,String mime){J.check(q.opt("audio") instanceof String,"Invalid audio");String data=J.req(q,"audio",MAX_AUDIO);byte[] b;try{b=Base64.getDecoder().decode(data);}catch(IllegalArgumentException e){throw new IllegalArgumentException("Invalid audio encoding");}J.check(b.length>=12&&Base64.getEncoder().encodeToString(b).equals(data),"Invalid audio encoding");boolean webm=b[0]==0x1a&&b[1]==0x45&&(b[2]&255)==0xdf&&(b[3]&255)==0xa3,ogg=b[0]==79&&b[1]==103&&b[2]==103&&b[3]==83,mp4=b[4]==102&&b[5]==116&&b[6]==121&&b[7]==112;J.check(mime.equals("audio/webm")?webm:mime.equals("audio/ogg")?ogg:mp4,"Invalid audio container");return data;}
 static String mediaKey(String key,String id){return key+"|"+id;}

 static boolean allowed(String from,String to,JSONObject cfg,boolean call){
  if(!VoiceSession174.eligible(from)||!VoiceSession174.eligible(to)||!cfg.optBoolean(call?"enabled":"messages",true))return false;
  if("ADMIN".equals(from))return true;
  if(call&&"CASHIER".equals(from)&&cfg.optBoolean("cashier"))return true;
  if("ADMIN".equals(to))return cfg.optBoolean("staffAdmin",true);
  if("MANAGER".equals(to))return cfg.optBoolean("staffManager",true);
  if("CASHIER".equals(to))return cfg.optBoolean("staffCashier",true);
  // Supervisors can reply to staff allowed to contact them; no unrestricted staff calling.
  if(!call&&"MANAGER".equals(from))return cfg.optBoolean("staffManager",true);
  if(!call&&"CASHIER".equals(from))return cfg.optBoolean("staffCashier",true);
  return cfg.optBoolean("staffPeers",false);
 }
 static final String[] USER_KEYS={"connect","receiveCall","call","message","voiceNote","receivePtt","sendPtt","remoteSpeaker","history"};
 static boolean ceiling179(String role,String k){return VoiceSession174.eligible(role)&&(!Arrays.asList("sendPtt","remoteSpeaker").contains(k)||VoiceSession174.pttCaller(role));}
 static JSONObject effective179(SQLiteDatabase d,String id){String role=Store.one(d,"SELECT role FROM users WHERE id=?",id);JSONObject old=load(d,"communicationPermission176",id),out=J.obj();for(String k:USER_KEYS)try{out.put(k,ceiling179(role,k)&&("ADMIN".equals(role)||old.optBoolean(k,k.equals("sendPtt")?old.optBoolean("call",true):true)));}catch(JSONException ex){throw new IllegalArgumentException(ex);}return out;}
 static boolean feature179(SQLiteDatabase d,String id,String k){JSONObject p=effective179(d,id);return VoiceSession174.eligible(role(d,id))&&p.optBoolean("connect")&&p.optBoolean(k);}
 static void save179(SQLiteDatabase d,String id,JSONObject requested)throws JSONException{String r=Store.one(d,"SELECT role FROM users WHERE id=?",id);J.check(VoiceSession174.eligible(r)&&!"ADMIN".equals(r),"Cannot restrict this role");JSONObject old=effective179(d,id),out=J.obj();for(String k:USER_KEYS){J.check(!requested.has(k)||requested.opt(k) instanceof Boolean,"Invalid communication permission");out.put(k,ceiling179(r,k)&&(requested.has(k)?requested.optBoolean(k):old.optBoolean(k)));}Store.put(d,"communicationPermission176",id,out);}
 static boolean userAllowed(SQLiteDatabase d,String id,boolean call){return feature179(d,id,call?"call":"message");}
 static String role(SQLiteDatabase d,String id){if(Store.entity(d,"userDisabled",id)!=null)return "";return Store.one(d,"SELECT role FROM users WHERE id=?",id);}
 static boolean permits(SQLiteDatabase d,String from,String to,JSONObject cfg,boolean call){return !from.equals(to)&&userAllowed(d,from,call)&&feature179(d,to,call?"receiveCall":"connect")&&allowed(role(d,from),role(d,to),cfg,call);}
 static boolean permitsPtt(SQLiteDatabase d,String from,String to,JSONObject cfg){return !from.equals(to)&&cfg.optBoolean("enabled")&&cfg.optBoolean("ptt")&&feature179(d,from,"sendPtt")&&feature179(d,to,"receivePtt");}
 static String thread(String a,String b){J.check(!a.equals(b)&&!a.contains("|")&&!b.contains("|"),"Invalid conversation");return a.compareTo(b)<0?a+"|"+b:b+"|"+a;}
 static JSONObject load(SQLiteDatabase d,String kind,String id){JSONObject x=Store.entity(d,kind,id);return x==null?J.obj():x;}
 static JSONObject inbox(SQLiteDatabase d,String id){return load(d,"chatInbox176",id);}
 static JSONObject summary(JSONObject index,String peer){JSONObject x=index.optJSONObject(peer);return x==null?J.obj():x;}
 static int unread(JSONObject index){int total=0;for(Iterator<String> it=index.keys();it.hasNext();)total+=Math.max(0,summary(index,it.next()).optInt("unread",0));return total;}
 static JSONArray directory(SQLiteDatabase d,Engine.Session s,JSONObject cfg,VoiceSession174 calls,long now){
  JSONArray out=new JSONArray();JSONObject index=inbox(d,s.id());Map<String,VoiceSession174.Person> online=new HashMap<>();for(VoiceSession174.Person p:calls.presence.values())if(now-p.seen<=VoiceSession174.ONLINE)online.put(p.id,p);
  try(Cursor c=d.rawQuery("SELECT id,username,role FROM users ORDER BY username COLLATE NOCASE LIMIT 256",null)){while(c.moveToNext()){
   String id=c.getString(0),name=c.getString(1),role=c.getString(2);if(id.equals(s.id())||!VoiceSession174.eligible(role)||Store.entity(d,"userDisabled",id)!=null)continue;
   boolean call=permits(d,s.id(),id,cfg,true),msg=permits(d,s.id(),id,cfg,false);JSONObject info=summary(index,id);
   if(!"ADMIN".equals(s.role())&&!call&&!msg&&!permitsPtt(d,s.id(),id,cfg)&&!info.has("last"))continue;
   JSONObject p=effective179(d,id);out.put(J.obj("id",id,"name",name,"role",role,"online",online.containsKey(id),"busy",calls.busy(id),"canCall",call,"canPtt",permitsPtt(d,s.id(),id,cfg),"pttReady",calls.listening(id,now),"canMessage",msg,"unread",info.optInt("unread",0),"last",info.optLong("last",0),"callAllowed",p.optBoolean("call",true),"messageAllowed",p.optBoolean("message",true)));
  }}return out;
 }
 static JSONObject feed(SQLiteDatabase d,Engine.Session s,JSONObject cfg){JSONObject index=inbox(d,s.id());JSONArray events=new JSONArray();if(cfg.optBoolean("messages",true)&&feature179(d,s.id(),"connect"))for(Iterator<String> it=index.keys();it.hasNext();){String peer=it.next();JSONObject x=summary(index,peer);if(x.optInt("unread",0)>0&&events.length()<256)events.put(J.obj("peer",peer,"id",x.optString("latest"),"count",x.optInt("unread",0),"seq",x.optInt("latestSeq",0),"kind",x.optString("latestKind","text"),"name",Store.one(d,"SELECT username FROM users WHERE id=?",peer)));}return J.obj("enabled",cfg.optBoolean("messages",true),"sound",cfg.optBoolean("messageSound",true),"background",cfg.optBoolean("background",true),"unread",cfg.optBoolean("messages",true)&&feature179(d,s.id(),"connect")?unread(index):0,"events",events);}
 static JSONObject run(SQLiteDatabase d,Engine.Session s,JSONObject cfg,JSONObject q)throws Exception{
  String op=q.optString("opVoice"),me=s.id();if(op.equals("chatPermission")){J.check("ADMIN".equals(s.role()),"Admin only");String id=J.req(q,"target",80);J.check(!id.equals(me)&&VoiceSession174.eligible(role(d,id)),"User unavailable");J.check(q.opt("call") instanceof Boolean&&q.opt("message") instanceof Boolean,"Invalid permission");save179(d,id,J.obj("call",q.optBoolean("call"),"message",q.optBoolean("message")));return J.obj("ok",true);}
  J.check(cfg.optBoolean("messages",true)&&feature179(d,me,"connect"),"Messaging disabled");String peer=J.req(q,"target",80);String key=thread(me,peer);J.check(VoiceSession174.eligible(role(d,peer)),"User unavailable");JSONObject chat=load(d,"chat176",key);JSONArray rows=J.arr(chat,"rows");JSONObject mine=inbox(d,me),theirs=inbox(d,peer);JSONObject own=summary(mine,peer),other=summary(theirs,me);
  if(op.equals("chatAudio")){
   String id=J.req(q,"id",80);for(int i=0;i<rows.length();i++){JSONObject m=rows.optJSONObject(i);if(id.equals(m.optString("id"))&&"voice".equals(m.optString("kind"))){J.check(i>=Math.max(0,rows.length()-PAGE)||cfg.optBoolean("messageHistory",true)&&feature179(d,me,"history"),"History permission denied");JSONObject media=Store.entity(d,"chatAudio178",mediaKey(key,id));J.check(media!=null,"Audio unavailable");return J.obj("ok",true,"audio",media.optString("audio"),"mime",media.optString("mime"));}}throw new IllegalArgumentException("Audio unavailable");
  }
  if(op.equals("chatSend")||op.equals("chatVoice")){
   J.check(permits(d,me,peer,cfg,false),"Message permission denied");boolean voice=op.equals("chatVoice");J.check(!voice||feature179(d,me,"voiceNote"),"Voice note permission denied");J.check(voice||q.opt("text") instanceof String,"Invalid message text");String id=J.req(q,"id",80),text=voice?"Voice note":J.req(q,"text",1000);String mime=voice?audioMime(q):"",audio=voice?audioData(q,mime):"";int duration=voice?(int)J.number(q,"duration",1,30):0;J.check(id.matches("[A-Za-z0-9-]{16,80}"),"Invalid message ID");
   for(int i=0;i<rows.length();i++){JSONObject m=rows.optJSONObject(i);if(m!=null&&id.equals(m.optString("id"))){J.check(me.equals(m.optString("from"))&&text.equals(m.optString("text"))&&voice=="voice".equals(m.optString("kind")),"Message ID already used");if(voice){JSONObject old=Store.entity(d,"chatAudio178",mediaKey(key,id));J.check(old!=null&&audio.equals(old.optString("audio"))&&mime.equals(old.optString("mime"))&&duration==m.optInt("duration",0),"Message ID already used");}return J.obj("ok",true,"replayed",true);}}
   J.check(rows.length()<MAX_MESSAGES,"Conversation storage limit reached; contact administrator");long now=J.now();int recent=0;for(int i=rows.length()-1;i>=0;i--){JSONObject m=rows.optJSONObject(i);if(m!=null&&me.equals(m.optString("from"))&&m.optLong("time",0)>=now-60000)recent++;}J.check(recent<30,"Too many messages; please wait");JSONObject quota=load(d,"chatQuota178","total");long used=quota.optLong("bytes",0);if(voice)J.check(used>=0&&used<=MAX_AUDIO_TOTAL-audio.length(),"Voice note storage limit reached; contact administrator");JSONObject entry=J.obj("id",id,"from",me,"text",text,"time",now,"seq",rows.length()+1);if(voice){entry.put("kind","voice");entry.put("duration",duration);}rows.put(entry);chat.put("rows",rows);own.put("last",now);other.put("last",now);other.put("latest",id);other.put("latestKind",voice?"voice":"text");other.put("latestSeq",rows.length());other.put("unread",other.optInt("unread",0)+1);mine.put(peer,own);theirs.put(me,other);
   d.beginTransaction();try{if(voice){Store.put(d,"chatAudio178",mediaKey(key,id),J.obj("audio",audio,"mime",mime));Store.put(d,"chatQuota178","total",J.obj("bytes",used+audio.length()));}Store.put(d,"chat176",key,chat);Store.put(d,"chatInbox176",me,mine);Store.put(d,"chatInbox176",peer,theirs);d.setTransactionSuccessful();}finally{d.endTransaction();}return J.obj("ok",true);
  }
  J.check(op.equals("chatRead")||op.equals("chatDelivered")||op.equals("chatThread"),"Unknown message action");J.check(rows.length()>0||permits(d,me,peer,cfg,false),"Conversation unavailable");
  if(op.equals("chatRead")||op.equals("chatDelivered")){int seq=(int)J.number(q,"seq",0,rows.length());int delivered=Math.max(own.optInt("delivered",0),seq);own.put("delivered",delivered);if(op.equals("chatRead")){int read=Math.max(own.optInt("read",0),seq),count=0;for(int i=read;i<rows.length();i++)if(!me.equals(rows.optJSONObject(i).optString("from")))count++;own.put("read",read);own.put("unread",count);}mine.put(peer,own);Store.put(d,"chatInbox176",me,mine);return J.obj("ok",true);}
  int end=rows.length(),before=q.optInt("before",0);if(before>0&&(cfg.optBoolean("messageHistory",true)&&feature179(d,me,"history")))end=Math.min(end,before-1);int start=Math.max(0,end-PAGE);JSONArray result=new JSONArray();for(int i=start;i<end;i++)result.put(rows.optJSONObject(i));return J.obj("ok",true,"messages",result,"lastSeq",rows.length(),"more",start>0&&(cfg.optBoolean("messageHistory",true)&&feature179(d,me,"history")),"canMessage",permits(d,me,peer,cfg,false),"myId",me,"read",cfg.optBoolean("readStatus",true)?other.optInt("read",0):0,"delivered",cfg.optBoolean("readStatus",true)?other.optInt("delivered",0):0);
 }
}
