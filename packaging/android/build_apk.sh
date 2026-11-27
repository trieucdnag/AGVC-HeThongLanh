#!/usr/bin/env bash
# Dựng file cài Android (.apk) HVAC-Calculator (ứng dụng AGVC_MoPhongTinhNhietLuong).
# Cần: Node 22+, JDK 21, Android SDK (ANDROID_HOME), Python 3 + Pillow.
#   bash build_apk.sh 1.10
# Có biến môi trường ANDROID_KEYSTORE_B64, ANDROID_KEYSTORE_PASSWORD, ANDROID_KEY_ALIAS, ANDROID_KEY_PASSWORD
# thì xuất bản phát hành đã ký (dùng được cho Google Play); không có thì xuất bản debug (cài trực tiếp).
set -euo pipefail
cd "$(dirname "$0")"
VERSION="${1:-1.0}"
APP="AGVC_HVAC-Calculator"

npm install --no-audit --no-fund
python3 chuan_bi_apk.py web
rm -rf android
npx cap add android
python3 chuan_bi_apk.py android --version "$VERSION"
npx cap sync android

mkdir -p output
cd android
chmod +x gradlew
if [ -n "${ANDROID_KEYSTORE_B64:-}" ]; then
  echo "$ANDROID_KEYSTORE_B64" | base64 -d > "$PWD/agvc.keystore"
  ./gradlew --no-daemon assembleRelease \
    -Pandroid.injected.signing.store.file="$PWD/agvc.keystore" \
    -Pandroid.injected.signing.store.password="$ANDROID_KEYSTORE_PASSWORD" \
    -Pandroid.injected.signing.key.alias="$ANDROID_KEY_ALIAS" \
    -Pandroid.injected.signing.key.password="$ANDROID_KEY_PASSWORD"
  cp app/build/outputs/apk/release/app-release.apk "../output/${APP}_Android_${VERSION}.apk"
  rm -f agvc.keystore
else
  ./gradlew --no-daemon assembleDebug
  cp app/build/outputs/apk/debug/app-debug.apk "../output/${APP}_Android_${VERSION}.apk"
fi
ls -la ../output
