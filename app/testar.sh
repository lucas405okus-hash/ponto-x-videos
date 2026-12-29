#!/bin/bash
mkdir -p /tmp/t; adb install -r /tmp/VideoComIA.apk; adb logcat -c
timeout 40 adb shell am start -n com.videocomia.curso/.Tela; sleep 12
foto(){ timeout 40 adb exec-out screencap -p > /tmp/t/$1.png; }
foto 1-aulas
adb shell wm size; adb shell input tap 540 700; sleep 14; foto 2-aula
adb shell input keyevent 4; sleep 2; foto 3-voltou
adb shell input tap 540 2230; sleep 2; foto 4-prompts
adb shell input tap 900 2230; sleep 2; foto 5-ferramentas
timeout 40 adb logcat -d | grep -iE "AndroidRuntime|chromium|MediaPlayer|videocomia" | tail -60 > /tmp/t/registro.txt
adb shell pidof com.videocomia.curso && echo VIVO >> /tmp/t/registro.txt
