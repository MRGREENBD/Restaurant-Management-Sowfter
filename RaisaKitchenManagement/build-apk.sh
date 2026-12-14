#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export GRADLE_USER_HOME="${GRADLE_USER_HOME:-$HOME/.gradle}"
if [[ -z "${ANDROID_HOME:-}" ]]; then export ANDROID_HOME="${ANDROID_SDK_ROOT:-$HOME/Android/Sdk}"; fi
[[ -f "$ANDROID_HOME/platforms/android-35/android.jar" ]] || { echo 'Install Android SDK Platform 35 and set ANDROID_HOME first.' >&2; exit 1; }
DIR="$GRADLE_USER_HOME/raisa-bootstrap"; mkdir -p "$DIR"
ZIP="$DIR/gradle-8.9-bin.zip"
if [[ ! -f "$DIR/gradle-8.9/bin/gradle" ]]; then
  curl -fL --retry 2 https://services.gradle.org/distributions/gradle-8.9-bin.zip -o "$ZIP"
  echo "d725d707bfabd4dfdc958c624003b3c80accc03f7037b5122c4b1d0ef15cecab  $ZIP" | sha256sum -c -
  unzip -q -o "$ZIP" -d "$DIR"
fi
"$DIR/gradle-8.9/bin/gradle" --no-daemon assembleDebug
sha256sum app/build/outputs/apk/debug/app-debug.apk
