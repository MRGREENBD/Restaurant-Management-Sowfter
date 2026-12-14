package com.raisakitchen.management;
import java.io.*;import java.nio.charset.StandardCharsets;import org.json.*;
final class CustomerFile146 {
 static final String[] FIELDS={"phone","name","address","road","coordinates","label"};
 static File create(File dir,JSONArray a,String format)throws Exception{File f=File.createTempFile("Raisa-customers-","."+format,dir);if(format.equals("xlsx")){try{CustomerSpreadsheet146.write(f,a);return f;}catch(Exception e){f.delete();throw e;}}try(Writer w=new OutputStreamWriter(new FileOutputStream(f),StandardCharsets.UTF_8)){if(format.equals("csv")){w.write('\uFEFF');w.write(String.join(",",FIELDS)+"\r\n");for(int i=0;i<a.length();i++){JSONObject x=a.getJSONObject(i);for(int j=0;j<FIELDS.length;j++){if(j>0)w.write(',');w.write(HistoryFile.csv(x.optString(FIELDS[j])));}w.write("\r\n");}}else{JSONArray rows=new JSONArray();for(int i=0;i<a.length();i++){JSONObject x=a.getJSONObject(i),r=J.obj();for(String k:FIELDS)r.put(k,x.optString(k));rows.put(r);}w.write(rows.toString());}return f;}catch(Exception e){f.delete();throw e;}}
}
