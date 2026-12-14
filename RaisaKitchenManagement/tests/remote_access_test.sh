#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
T=$(mktemp -d);trap 'rm -rf "$T"' EXIT
D=app/src/main/java/com/raisakitchen/management
javac -d "$T" tests/retired_jvm/org/json/*.java $(find tests/remote_jvm -name '*.java') "$D/RemotePolicy.java" "$D/RemoteAccess.java" "$D/ConnectionIssue.java" "$D/J.java"
java -cp "$T" com.raisakitchen.management.RemoteAccessTest
