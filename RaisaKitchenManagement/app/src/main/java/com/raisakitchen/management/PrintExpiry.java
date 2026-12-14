package com.raisakitchen.management;
import android.database.sqlite.SQLiteDatabase;
import org.json.JSONObject;
final class PrintExpiry {
 static final long MAX_AGE_MS=60L*60*1000;
 static JSONObject settings(SQLiteDatabase d){JSONObject o=Store.entity(d,"setting","printSettings");return validate(o==null?J.obj():o);}
 static JSONObject validate(JSONObject o){int m=o.optInt("minutes",60);J.check(m==15||m==30||m==60||m==120||m==180,"Invalid print expiry");return J.obj("minutes",m,"autoRetry",o.optBoolean("autoRetry",true),"notify",o.optBoolean("notify",true));}
 static long cutoff(SQLiteDatabase d,long now){return now-settings(d).optInt("minutes",60)*60000L;}
 static String cutoffArg(SQLiteDatabase d,long now){return Long.toString(cutoff(d,now));}
 static void expire(SQLiteDatabase d,long now){
  d.execSQL("UPDATE print_jobs SET state='EXPIRED',error=error || ' | Drawer command expired' WHERE state IN ('PENDING','FAILED') AND payload LIKE ? AND created<=?",new Object[]{"%\"title\":\"CASH DRAWER\"%",now-10000});
  d.execSQL("UPDATE print_jobs SET state=CASE WHEN state='NEEDS_REVIEW' THEN 'EXPIRED_REVIEW' ELSE 'EXPIRED' END,error=error || CASE WHEN state='NEEDS_REVIEW' THEN ' | Expired; verify paper before reprinting' ELSE ' | Expired; not sent' END WHERE state IN ('PENDING','FAILED','NEEDS_REVIEW') AND created<=?",new Object[]{cutoff(d,now)});
 }
}
