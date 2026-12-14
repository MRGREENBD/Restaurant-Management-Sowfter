package com.raisakitchen.management;
/** Retention namespaces; preserve old manual/safety snapshots, including ambiguous legacy automatic names. */
final class BackupNames162 {
 static boolean legacy(String name){return name!=null&&name.matches("raisa-[0-9]+\\.json");}
 static boolean privateName(String name){return name!=null&&name.matches("v159-(SAFETY-|AUTO-)?(FULL|SETTINGS)-[0-9]+-[a-f0-9]{8}\\.json");}
 static boolean automatic(String name){return privateName(name)&&name.startsWith("v159-AUTO-FULL-");}
}
