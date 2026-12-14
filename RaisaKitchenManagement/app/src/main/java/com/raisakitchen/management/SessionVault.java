package com.raisakitchen.management;
import android.content.*;import android.security.keystore.*;import android.util.Base64;import javax.crypto.*;import javax.crypto.spec.GCMParameterSpec;import java.security.KeyStore;import java.nio.charset.StandardCharsets;import org.json.*;
/** Local session credential is encrypted with a non-exportable Android Keystore key. */
final class SessionVault {
 static final String KEY="raisa-session-v1",PREF="encryptedSession";
 static synchronized javax.crypto.SecretKey key()throws Exception{KeyStore ks=KeyStore.getInstance("AndroidKeyStore");ks.load(null);if(!ks.containsAlias(KEY)){KeyGenerator gen=KeyGenerator.getInstance("AES","AndroidKeyStore");gen.init(new KeyGenParameterSpec.Builder(KEY,KeyProperties.PURPOSE_ENCRYPT|KeyProperties.PURPOSE_DECRYPT).setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).setKeySize(256).build());gen.generateKey();}return (javax.crypto.SecretKey)ks.getKey(KEY,null);}
 static void save(SharedPreferences p,JSONObject o)throws Exception{Cipher c=Cipher.getInstance("AES/GCM/NoPadding");c.init(Cipher.ENCRYPT_MODE,key());String s=Base64.encodeToString(c.getIV(),Base64.NO_WRAP)+":"+Base64.encodeToString(c.doFinal(o.toString().getBytes(StandardCharsets.UTF_8)),Base64.NO_WRAP);J.check(p.edit().putString(PREF,s).commit(),"Cannot save session");}
 static JSONObject load(SharedPreferences p)throws Exception{String s=p.getString(PREF,"");if(s.isEmpty())return null;String[] parts=s.split(":",2);Cipher c=Cipher.getInstance("AES/GCM/NoPadding");c.init(Cipher.DECRYPT_MODE,key(),new GCMParameterSpec(128,Base64.decode(parts[0],Base64.NO_WRAP)));return J.parse(new String(c.doFinal(Base64.decode(parts[1],Base64.NO_WRAP)),StandardCharsets.UTF_8));}
 static void clear(SharedPreferences p){p.edit().remove(PREF).commit();}
}
