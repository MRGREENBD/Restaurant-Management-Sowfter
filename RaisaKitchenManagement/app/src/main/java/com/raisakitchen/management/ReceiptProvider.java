package com.raisakitchen.management;
import android.content.*;
import android.database.*;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import java.io.*;
import java.util.*;
/** Read-only provider. Android grants only the selected PDF URI to share targets. */
public final class ReceiptProvider extends ContentProvider {
 static Uri uri(Context c,File f){return new Uri.Builder().scheme("content").authority(c.getPackageName()+".receipts").appendPath(f.getName()).build();}
 private File resolve(Uri u)throws FileNotFoundException{List<String> p=u.getPathSegments();if(p.size()!=1||!p.get(0).matches("Raisa-[A-Za-z0-9-]{1,100}\\.pdf"))throw new FileNotFoundException();File f=new File(new File(getContext().getCacheDir(),"receipts"),p.get(0));if(!f.isFile())throw new FileNotFoundException();return f;}
 @Override public boolean onCreate(){return true;}
 @Override public String getType(Uri u){return "application/pdf";}
 @Override public ParcelFileDescriptor openFile(Uri u,String mode)throws FileNotFoundException{if(!"r".equals(mode))throw new FileNotFoundException("Read only");return ParcelFileDescriptor.open(resolve(u),ParcelFileDescriptor.MODE_READ_ONLY);}
 @Override public Cursor query(Uri u,String[] projection,String selection,String[] args,String sort){try{File f=resolve(u);String[] requested=projection==null?new String[]{OpenableColumns.DISPLAY_NAME,OpenableColumns.SIZE}:projection;ArrayList<String> names=new ArrayList<>();ArrayList<Object> values=new ArrayList<>();for(String n:requested){if(n.equals(OpenableColumns.DISPLAY_NAME)){names.add(n);values.add(f.getName());}else if(n.equals(OpenableColumns.SIZE)){names.add(n);values.add(f.length());}}MatrixCursor c=new MatrixCursor(names.toArray(new String[0]));c.addRow(values);return c;}catch(FileNotFoundException e){return null;}}
 @Override public Uri insert(Uri u,ContentValues v){throw new UnsupportedOperationException();}
 @Override public int update(Uri u,ContentValues v,String s,String[] a){throw new UnsupportedOperationException();}
 @Override public int delete(Uri u,String s,String[] a){throw new UnsupportedOperationException();}
}
