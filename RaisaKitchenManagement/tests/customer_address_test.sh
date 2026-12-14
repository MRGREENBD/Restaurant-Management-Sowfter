#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
D=app/src/main/java/com/raisakitchen/management
T=$(mktemp -d);trap 'rm -rf "$T"' EXIT
javac -d "$T" tests/retired_jvm/org/json/*.java tests/driver_jvm/android/database/Cursor.java $(find tests/customer_jvm -name '*.java') "$D/Customers.java" "$D/CustomerPhone.java" "$D/J.java" "$D/PrintStudio.java" "$D/CustomerBook.java" "$D/RolePolicy.java" "$D/CustomerFile146.java" "$D/CustomerSpreadsheet146.java" "$D/HistoryFile.java"
java -cp "$T" com.raisakitchen.management.CustomerAddressTest

java -cp "$T" com.raisakitchen.management.PrintStudioTest

java -cp "$T" com.raisakitchen.management.CustomerBook146Test

java -cp "$T" com.raisakitchen.management.CustomerSpreadsheet146Test
