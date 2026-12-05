#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tools="$ANDROID_HOME/build-tools/35.0.0"
platform="$ANDROID_HOME/platforms/android-35/android.jar"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/classes" "$work/dex" "$work/assets" build
if [[ -f ../web/index.html ]]; then
  cp ../web/index.html "$work/assets/index.html"
else
  cat ../web/index.html.gz.part-* | gzip -dc > "$work/assets/index.html"
  python3 ../web/update_r60.py "$work/assets/index.html"
fi
"$tools/aapt2" compile --dir res -o "$work/res.zip"
"$tools/aapt2" link -o "$work/game.apk" -I "$platform" --manifest AndroidManifest.xml --min-sdk-version 26 --target-sdk-version 35 --version-code "$VERSION_CODE" --version-name "1.0.$VERSION_CODE" -A "$work/assets" "$work/res.zip"
if [[ -n "${ECJ_JAR:-}" ]]; then
  java -jar "$ECJ_JAR" -encoding UTF-8 -1.8 -classpath "$platform" -d "$work/classes" GameActivity.java
else
  javac -encoding UTF-8 -source 8 -target 8 -classpath "$platform" -d "$work/classes" GameActivity.java
fi
mapfile -t classes < <(find "$work/classes" -name '*.class')
"$tools/d8" --min-api 26 --lib "$platform" --output "$work/dex" "${classes[@]}"
(cd "$work/dex" && zip -q "$work/game.apk" classes.dex)
"$tools/zipalign" -f 4 "$work/game.apk" "$work/aligned.apk"
"$tools/apksigner" sign --ks "$GAIA_SIGNING_KEY" --ks-key-alias gaia --ks-pass env:GAIA_SIGNING_PASSWORD --out build/Gaia.apk "$work/aligned.apk"
"$tools/apksigner" verify --verbose --print-certs build/Gaia.apk
