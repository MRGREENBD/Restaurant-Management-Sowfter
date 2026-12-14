#!/usr/bin/env bash
# Test actual pure counting logic with minimal JSON boundary doubles; no Android runtime needed.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/org/json" "$tmp/com/raisakitchen/management"
printf '%s\n' 'package org.json; public class JSONObject {}' > "$tmp/org/json/JSONObject.java"
printf '%s\n' 'package com.raisakitchen.management; final class J { static org.json.JSONObject obj(Object... a){return new org.json.JSONObject();} }' > "$tmp/com/raisakitchen/management/J.java"
javac -d "$tmp" "$tmp/org/json/JSONObject.java" "$tmp/com/raisakitchen/management/J.java" app/src/main/java/com/raisakitchen/management/OrderCounts.java tests/OrderCountsTest.java
java -cp "$tmp" com.raisakitchen.management.OrderCountsTest
