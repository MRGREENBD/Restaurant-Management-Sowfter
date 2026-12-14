#!/usr/bin/env bash
# Compile actual Voice174 adapter and call model against minimal Android/DB boundary doubles.
set -euo pipefail
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/stubs/android/database/sqlite" "$T/stubs/com/raisakitchen/management" "$T/classes"
cat > "$T/stubs/android/database/sqlite/SQLiteDatabase.java" <<'JAVA'
package android.database.sqlite;
public class SQLiteDatabase {public android.database.Cursor rawQuery(String q,String[] a){return new android.database.Cursor();}public void beginTransaction(){}public void setTransactionSuccessful(){}public void endTransaction(){}}
JAVA
cat > "$T/stubs/android/database/Cursor.java" <<'JAVA'
package android.database;
public class Cursor implements AutoCloseable {public boolean moveToNext(){return false;}public String getString(int i){return "";}public void close(){}}
JAVA
cat > "$T/stubs/com/raisakitchen/management/Store.java" <<'JAVA'
package com.raisakitchen.management;
import android.database.sqlite.SQLiteDatabase;
import org.json.JSONObject;
final class Store {
 static final java.util.Map<String,String> roles=new java.util.HashMap<>();
 static final java.util.Map<String,String> data=new java.util.HashMap<>();
 static String one(SQLiteDatabase d,String sql,String... args){return sql.contains("SELECT role")?roles.get(args[0]):null;}
 static JSONObject entity(SQLiteDatabase d,String kind,String id){String raw=data.get(kind+":"+id);return raw==null?null:J.parse(raw);}
 static void put(SQLiteDatabase d,String kind,String id,JSONObject value){data.put(kind+":"+id,value.toString());}
}
JAVA
cat > "$T/stubs/com/raisakitchen/management/Engine.java" <<'JAVA'
package com.raisakitchen.management;
final class Engine {
 static final class Session {
  final String id,role; Session(){this("","");}Session(String i,String r){id=i;role=r;}
  String id(){return id;}
  String name(){return id;}
  String role(){return role;}
 }
}
JAVA
D=app/src/main/java/com/raisakitchen/management
javac -d "$T/classes" tests/retired_jvm/org/json/*.java tests/remote_jvm/android/os/SystemClock.java "$T"/stubs/android/database/*.java "$T"/stubs/android/database/sqlite/*.java "$T"/stubs/com/raisakitchen/management/*.java "$D"/{J,VoiceSession174,Voice174,Communication176}.java tests/VoiceSession174Test.java tests/Communication176Test.java
java -cp "$T/classes" com.raisakitchen.management.VoiceSession174Test
java -cp "$T/classes" com.raisakitchen.management.Communication176Test
printf '%s\n' 'PASS: actual Voice174 adapter and VoiceSession174 compiled against boundary doubles.'
