#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d);trap 'rm -rf "$tmp"' EXIT
javac -d "$tmp" tests/retired_jvm/org/json/*.java tests/retired_jvm/com/raisakitchen/management/RetiredDataTest.java app/src/main/java/com/raisakitchen/management/RetiredData.java
java -cp "$tmp" com.raisakitchen.management.RetiredDataTest
