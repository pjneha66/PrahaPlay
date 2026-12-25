#!/bin/sh
# Builds every installer for a release, named as the app's updater and PrahaPlay Assistant look for them,
# into dist/v<version>/. The version is AppVersion.kt's. Nothing is uploaded: that is tools/publish.sh.
#   sh tools/release.sh            everything (about 20 minutes)
#   ONLY="android mac" sh tools/release.sh
set -eu
cd "$(dirname "$0")/.."
export JAVA_HOME="${JAVA_HOME:-$HOME/Library/Java/JavaVirtualMachines/azul-21.0.5/Contents/Home}"
V=$(sed -n 's/.*APP_VERSION = "\([^"]*\)".*/\1/p' shared/src/commonMain/kotlin/AppVersion.kt)
OUT="dist/v$V"; mkdir -p "$OUT"
ONLY="${ONLY:-android mac windows linux iphone}"
[ -f keystore.properties ] || { echo "keystore.properties missing: Android releases must be signed with the PrahaPlay key (~/.prahaplay)" >&2; exit 1; }
echo "PrahaPlay $V -> $OUT"
# Nothing is built where Settings' search misses a line, or a language a phrase: the test says which.
./gradlew --offline -q :shared:jvmTest --tests '*SettingsFoundTest*' --tests '*LangTest*' || { echo "Not built: see the test above (SettingsIndex.kt, or words missing in a language)" >&2; exit 1; }

for p in $ONLY; do case $p in
android)
  ./gradlew --offline -q -Pkotlin.incremental=false :androidApp:assembleRelease :androidApp:assembleTv
  # PrahaPlay TV's beside the phones' ("-tv-" is how the updater tells them apart, updateApk).
  # Named 64bit and 32bit, as apps up to 1.4.1 would take one with their chip's own word in its name.
  T=androidApp/build/outputs/apk/tv
  cp $T/androidApp-arm64-v8a-tv.apk "$OUT/prahaplay-android-tv-64bit-v$V.apk"
  cp $T/androidApp-armeabi-v7a-tv.apk "$OUT/prahaplay-android-tv-32bit-v$V.apk"
  A=androidApp/build/outputs/apk/release
  cp $A/androidApp-arm64-v8a-release.apk "$OUT/prahaplay-android-arm64-v8a-v$V.apk"
  cp $A/androidApp-armeabi-v7a-release.apk "$OUT/prahaplay-android-armeabi-v7a-v$V.apk" ;;
mac)
  ./gradlew --offline -q -Pkotlin.incremental=false :desktopApp:createDistributable
  T=$(mktemp -d); ditto desktopApp/build/compose/binaries/main/app/PrahaPlay.app "$T/PrahaPlay.app"
  /usr/libexec/PlistBuddy -c "Set :CFBundleShortVersionString ${V%%-*}" -c "Set :CFBundleVersion $V" "$T/PrahaPlay.app/Contents/Info.plist"
  codesign --force --deep -s - "$T/PrahaPlay.app"
  (cd "$T" && ditto -c -k --keepParent PrahaPlay.app "prahaplay.zip")
  mv "$T/prahaplay.zip" "$OUT/prahaplay-macos-arm64-v$V.zip"
  sh tools/mac-dmg.sh "$T/PrahaPlay.app" "$OUT/prahaplay-macos-arm64-v$V.dmg"
  rm -rf "$T" ;;
windows)
  WINJDK=${WINJDK:-$HOME/.prahaplay/build/win-jdk} PY=${PY:-$HOME/.prahaplay/build/venv/bin/python} sh tools/windows.sh >/dev/null
  cp desktopApp/build/windows/PrahaPlay-windows-x64.zip "$OUT/prahaplay-windows-x64-v$V.zip"
  sh tools/windows-setup.sh "$OUT/prahaplay-windows-x64-setup-v$V.exe" >/dev/null ;;
linux)
  # Through Docker: tools/linux.sh, which also tries each one on a plain Ubuntu.
  for a in x64 arm64; do ARCH=$a sh tools/linux.sh "$OUT/prahaplay-linux-$a-v$V.AppImage" >/dev/null; done
  # And each as a Flatpak, made from that AppImage (tools/linux-flatpak.sh).
  for a in x64 arm64; do ARCH=$a sh tools/linux-flatpak.sh "$OUT/prahaplay-linux-$a-v$V.AppImage" "$OUT/prahaplay-linux-$a-v$V.flatpak" >/dev/null; done ;;
iphone)
  GRADLE=" " sh tools/iphone.sh device >/dev/null
  cp iosApp/build/device/PrahaPlay-ios-unsigned.ipa "$OUT/prahaplay-ios-unsigned-v$V.ipa" ;;
esac; done
(cd "$OUT" && shasum -a 256 prahaplay-* > SHA256SUMS.txt)
ls -la "$OUT"
