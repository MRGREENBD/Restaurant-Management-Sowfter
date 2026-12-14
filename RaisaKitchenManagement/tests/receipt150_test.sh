#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
D=app/src/main/java/com/raisakitchen/management
T=$(mktemp -d);trap 'rm -rf "$T"' EXIT
javac -d "$T" tests/retired_jvm/org/json/*.java tests/driver_jvm/android/database/Cursor.java $(find tests/customer_jvm/android -name '*.java') $(find tests/customer_jvm -name Store.java) tests/receipt150_jvm/com/raisakitchen/management/ReceiptRows150Test.java "$D/J.java" "$D/PrintStudio.java" "$D/ReceiptRows150.java" "$D/KitchenRows151.java" tests/receipt150_jvm/com/raisakitchen/management/KitchenRows151Test.java
java -cp "$T" com.raisakitchen.management.ReceiptRows150Test
java -cp "$T" com.raisakitchen.management.KitchenRows151Test
