#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
D=app/src/main/java/com/raisakitchen/management
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
javac -d "$T" tests/retired_jvm/org/json/*.java $(find tests/driver_jvm -name '*.java') "$D/Financial173.java" "$D/FinancialMath173.java" "$D/OperationReplay162.java" "$D/DriverOps.java" "$D/Settlement166.java" "$D/Settlement167.java" "$D/Payment167.java" "$D/QuickPolicy.java" "$D/PaymentMath.java" "$D/Workflow163.java" "$D/CustomerPhone.java" "$D/OrderHistory.java" "$D/HistoryFile.java" "$D/CatalogOps.java" "$D/Variants.java" "$D/J.java" "$D/RolePolicy.java"
java -cp "$T" com.raisakitchen.management.DriverOpsTest
java -cp "$T" com.raisakitchen.management.Settlement166Test
java -cp "$T" com.raisakitchen.management.Settlement167Test
java -cp "$T" com.raisakitchen.management.CatalogOpsTest

java -cp "$T" com.raisakitchen.management.History144Test

java -cp "$T" com.raisakitchen.management.Workflow163Test

java -cp "$T" com.raisakitchen.management.Financial173Test
