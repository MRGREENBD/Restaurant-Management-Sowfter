package com.raisakitchen.management;
import android.database.sqlite.SQLiteDatabase;
import org.json.*;
/** Separate public visual profiles, never includes credentials or order data. */
final class DisplayStudio161 {
 static JSONObject validate(JSONObject q, String kind) {
  J.check(q!=null,"Display profile required");
  return J.obj("theme",MenuDisplay157.choice(q,"theme","EMERALD","EMERALD","BLACK","LIGHT","BLUE","GLASS","COMPACT"),"boxStyle",MenuDisplay157.choice(q,"boxStyle","CLASSIC","CLASSIC","OUTLINE","RIBBON","MINIMAL","PREMIUM","COMPACT"),"columns",q.has("columns")?J.number(q,"columns",1,9007199254740991L):4L,"minCard",MenuDisplay157.integer(q,"minCard",kind.equals("KITCHEN")?220:150,90,400),"font",MenuDisplay157.integer(q,"font",100,75,175),"gap",MenuDisplay157.integer(q,"gap",8,2,24),"radius",MenuDisplay157.integer(q,"radius",10,0,24),"animation",q.optBoolean("animation",true),"interval",MenuDisplay157.integer(q,"interval",20,10,120),"duration",MenuDisplay157.integer(q,"duration",1800,500,3000),"effect",MenuDisplay157.choice(q,"effect","MIXED","BORDER","HEADER","MIXED"),"banner",J.text(q,"banner",180),"showBanner",q.optBoolean("showBanner",false),"full",q.optBoolean("full",false),"awake",q.optBoolean("awake",true),"orientation",MenuDisplay157.choice(q,"orientation","AUTO","AUTO","LANDSCAPE","PORTRAIT"),"rotate",q.optBoolean("rotate",true),"pageSeconds",MenuDisplay157.integer(q,"pageSeconds",20,5,120));
 }
 static JSONObject config(SQLiteDatabase d,String kind){JSONObject p=Store.entity(d,"setting","display161"+kind);if(p==null){p=J.obj();if(kind.equals("KITCHEN"))p=J.obj("columns",Engine.presentation(d).optInt("kdsColumns",4));}return validate(p,kind);}
 static void save(SQLiteDatabase d,JSONObject q){String kind=MenuDisplay157.choice(q,"kind","","KITCHEN","EXTERNAL");Store.put(d,"setting","display161"+kind,validate(q.optJSONObject("data"),kind));}
}
