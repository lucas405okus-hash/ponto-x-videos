#!/bin/bash
mkdir -p /tmp/t; adb install -r /tmp/VideoComIA.apk; adb logcat -c
timeout 40 adb shell am start -n com.videocomia.curso/.Tela; sleep 14
foto(){ timeout 40 adb exec-out screencap -p > /tmp/t/$1.png; }
S=$(adb shell wm size | grep -oE '[0-9]+x[0-9]+' | tail -1); L=${S%x*}; H=${S#*x}; echo "tela $L $H"
foto 1-aulas
adb shell input tap $((L/2)) $((H*94/100)); sleep 3; foto 2-prompts
adb shell input tap $((L*85/100)) $((H*94/100)); sleep 3; foto 3-ferramentas
adb shell input tap $((L*15/100)) $((H*94/100)); sleep 3
timeout 40 adb shell input tap $((L/2)) $((H*25/100)); sleep 10; foto 4-aula
sleep 6; foto 5-aula-depois
timeout 40 adb logcat -d | grep -iE "AndroidRuntime|chromium|MediaCodec|videocomia" | tail -80 > /tmp/t/registro.txt
timeout 20 adb shell pidof com.videocomia.curso && echo VIVO >> /tmp/t/registro.txt
true
