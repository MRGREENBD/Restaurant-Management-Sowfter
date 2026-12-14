#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
D=app/src/main/java/com/raisakitchen/management
javac -d "$T" tests/retired_jvm/org/json/*.java "$D/J.java" "$D/VoiceSession174.java" tests/VoiceSession174Test.java
java -cp "$T" com.raisakitchen.management.VoiceSession174Test
