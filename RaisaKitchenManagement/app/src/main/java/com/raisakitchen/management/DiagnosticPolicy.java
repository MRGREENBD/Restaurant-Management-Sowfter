package com.raisakitchen.management;
import java.util.*;
final class DiagnosticPolicy {
 static String action(String a){return Arrays.asList("usbPermission","btPermission","printerDevices","printerTest","encryptedExport","exportBackup","restoreChoose","diagnostics","diagnosticsExport","connectionTest","autoReconnect","configure","repairHost","login","resume","state","pay","bill","draft","order","workflowEvents","navigationSettings","fontSize","driverCorrectCollection","catalogOrder","catalogToggle","catalogBulk").contains(a)?a:"other";}
 static String reason(Throwable e){if(e instanceof ConnectionIssue)return ((ConnectionIssue)e).code;String m=String.valueOf(e.getMessage());if((m.equals("address required")||m.equals("Select a USB printer first")))return "USB_ADDRESS_REQUIRED";if(m.equals("password required"))return "PASSPHRASE_REQUIRED";if(m.equals("USB printer not found"))return "USB_NOT_FOUND";if(m.equals("Login required"))return "LOGIN_REQUIRED";if(m.startsWith("Passphrase too short")||m.startsWith("Backup passphrase:"))return "PASSPHRASE_LENGTH";return e instanceof IllegalArgumentException?"INVALID_INPUT":"UNEXPECTED_ERROR";}
 static boolean passphraseValid(String s){return s!=null&&s.trim().length()>=12&&s.length()<=256;}
 static boolean usbSelected(String type,String address){return "USB".equals(type)&&address!=null&&!address.trim().isEmpty()&&address.length()<=120;}
}
