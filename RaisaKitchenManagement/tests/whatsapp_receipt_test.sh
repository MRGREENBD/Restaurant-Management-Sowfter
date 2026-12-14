#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
D=app/src/main/java/com/raisakitchen/management
T=$(mktemp -d);trap 'rm -rf "$T"' EXIT
javac -d "$T" tests/retired_jvm/org/json/*.java tests/whatsapp_jvm/com/raisakitchen/management/*.java "$D/J.java" "$D/WhatsAppReceipt.java"
java -cp "$T" com.raisakitchen.management.WhatsAppReceiptTest
