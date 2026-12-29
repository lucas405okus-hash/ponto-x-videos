#!/bin/bash
# Monta o APK só com as ferramentas do Android, sem Gradle
set -euo pipefail
cd "$(dirname "$0")"; BT=$(ls -d $ANDROID_HOME/build-tools/3[4-6]*/ | sort -V | tail -1); PL=$(ls $ANDROID_HOME/platforms/android-3[4-6]/android.jar | sort -V | tail -1); O=/tmp/obra; rm -rf $O; mkdir -p $O/cls
${BT}aapt2 compile --dir res -o $O/res.zip
${BT}aapt2 link -o $O/base.apk -I $PL --manifest AndroidManifest.xml -A assets --min-sdk-version 24 --target-sdk-version 35 --version-code ${1:-1} --version-name "0.1.${1:-1}" $O/res.zip
javac -source 11 -target 11 -classpath $PL -d $O/cls $(find java -name '*.java')
${BT}d8 --release --min-api 24 --lib $PL --output $O $(find $O/cls -name '*.class')
(cd $O && zip -q base.apk classes.dex)
${BT}zipalign -f 4 $O/base.apk $O/al.apk
${BT}apksigner sign --ks chave_teste.p12 --ks-type PKCS12 --ks-pass pass:videocomia --out ${2:-/tmp/VideoComIA.apk} $O/al.apk
