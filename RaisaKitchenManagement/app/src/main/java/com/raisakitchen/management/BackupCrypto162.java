package com.raisakitchen.management;
import java.security.*;import java.util.Arrays;import javax.crypto.*;import javax.crypto.spec.*;
final class BackupCrypto162 {
 static byte[] key(String password,byte[] salt,int rounds)throws Exception{if(password==null||password.length()<12||password.length()>256)throw new IllegalArgumentException("Backup passphrase: 12–256 characters");PBEKeySpec spec=new PBEKeySpec(password.toCharArray(),salt,rounds,256);try{return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).getEncoded();}finally{spec.clearPassword();}}
 static byte[] decrypt(byte[] data,String pass,byte[] magic,int rounds)throws Exception{byte[] k=key(pass,Arrays.copyOfRange(data,8,24),rounds);try{Cipher c=Cipher.getInstance("AES/GCM/NoPadding");c.init(Cipher.DECRYPT_MODE,new SecretKeySpec(k,"AES"),new GCMParameterSpec(128,Arrays.copyOfRange(data,24,36)));c.updateAAD(magic);return c.doFinal(data,36,data.length-36);}finally{Arrays.fill(k,(byte)0);}}
 static byte[] decode(byte[] data,String pass,byte[] magic,int rounds)throws Exception{try{return decrypt(data,pass,magic,rounds);}catch(AEADBadTagException wrong){String legacy=pass.trim();if(legacy.equals(pass)||legacy.length()<12)throw wrong;return decrypt(data,legacy,magic,rounds);}}
}
