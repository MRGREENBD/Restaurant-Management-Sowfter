#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cat > "$tmp/WorkflowAlert153Test.java" <<'JAVA'
package com.raisakitchen.management;
import java.util.*;
public class WorkflowAlert153Test {
 static void check(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args){
  check(WorkflowAlertPolicy.once("KITCHEN_NEW"));check(WorkflowAlertPolicy.once("KITCHEN_MODIFIED"));check(WorkflowAlertPolicy.once("FOOD_READY"));check(WorkflowAlertPolicy.once("BILL"));
  check(WorkflowAlertPolicy.due(null,0,30));check(!WorkflowAlertPolicy.due(0L,29999,30));check(!WorkflowAlertPolicy.due(0L,30000,30));check(!WorkflowAlertPolicy.due(0L,999999,0));
  Set<String> saved=new HashSet<>();String first=WorkflowAlertPolicy.key("KITCHEN_NEW","order1","event1");check(saved.add(first));for(int i=0;i<100;i++)check(!saved.add(WorkflowAlertPolicy.key("KITCHEN_NEW","order1","event1")));Set<String> restarted=new HashSet<>(saved);check(!restarted.add(first));check(restarted.add(WorkflowAlertPolicy.key("KITCHEN_MODIFIED","order1","event2")));check(restarted.add(WorkflowAlertPolicy.key("KITCHEN_NEW","order2","event1")));
  System.out.println("PASS: workflow event keys, 100 repeat polls, simulated ledger reload, new revision, one-time bill alerts");
 }
}
JAVA
javac -d "$tmp" app/src/main/java/com/raisakitchen/management/WorkflowAlertPolicy.java "$tmp/WorkflowAlert153Test.java"
java -cp "$tmp" com.raisakitchen.management.WorkflowAlert153Test
node tests/workflow_alert153_test.js
