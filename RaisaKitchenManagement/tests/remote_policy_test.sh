#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
T=$(mktemp -d);trap 'rm -rf "$T"' EXIT
javac -d "$T" app/src/main/java/com/raisakitchen/management/RemotePolicy.java tests/RemotePolicyTest.java
java -cp "$T" com.raisakitchen.management.RemotePolicyTest
