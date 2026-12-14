#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
T=$(mktemp -d);trap 'rm -rf "$T"' EXIT
D=app/src/main/java/com/raisakitchen/management
javac -d "$T" tests/retired_jvm/org/json/*.java "$D"/{J,OrderInput162,BackupNames162,OperationReplay162,PaymentMath,QueueCounter162,RestoreRows162,BackupCrypto162}.java tests/Audit162Test.java
java -cp "$T" com.raisakitchen.management.Audit162Test
javac -d "$T" "$D/PaymentMath.java" tests/PaymentMathTest.java
java -cp "$T" com.raisakitchen.management.PaymentMathTest
