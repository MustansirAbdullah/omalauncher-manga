#!/bin/bash
# bash build.sh here|steps : makes here.apk or steps.apk. No Gradle: needs a JDK, python and the Android SDK (platform 34, build-tools 34 or newer)
# ANDROID_HOME must be set. Makes a signing key of your own, key.jks, the first time: keep it, updates need the same one.
set -e; cd "$(dirname "$0")"; A=${1:?here or steps}; [ -d "$A/src" ]
BT=$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1); J="$ANDROID_HOME/platforms/android-34/android.jar"
rm -rf out; mkdir -p out/c out/d
javac -source 8 -target 8 -nowarn -bootclasspath "$J" -classpath "$BT/core-lambda-stubs.jar" -d out/c $(find "$A/src" -name '*.java')
"$BT/aapt2" link -o out/a.apk -I "$J" --manifest "$A/AndroidManifest.xml"
"$BT/d8" --release --min-api 34 --lib "$J" --output out/d $(find out/c -name '*.class')
python3 -c 'import zipfile; z = zipfile.ZipFile("out/a.apk", "a", zipfile.ZIP_DEFLATED); z.write("out/d/classes.dex", "classes.dex"); z.close()'
[ -f key.jks ] || keytool -genkeypair -keystore key.jks -storepass android -keypass android -alias k -keyalg RSA -keysize 2048 -validity 20000 -dname "CN=$A"
"$BT/zipalign" -f 4 out/a.apk out/b.apk; "$BT/apksigner" sign --ks key.jks --ks-pass pass:android --out "$A.apk" out/b.apk; ls -l "$A.apk"
