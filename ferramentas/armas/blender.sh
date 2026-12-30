#!/bin/bash
# Blender 4.5 em ~/bl; com "mpfb" instala também o gerador de pessoas (corpo CC0)
set -e
mkdir -p ~/bl
if [ ! -x ~/bl/blender ]; then sleep $((RANDOM % 12)); for v in 4.5.4 4.5.3 4.5.0; do curl -fsSL --retry 5 --retry-all-errors --retry-delay 8 "https://download.blender.org/release/Blender4.5/blender-$v-linux-x64.tar.xz" | tar -xJ -C ~/bl --strip-components=1 && break; done; fi
if [ "$1" = mpfb ]; then
  rm -rf /tmp/mpfb2 && git clone -q --depth 1 https://github.com/makehumancommunity/mpfb2 /tmp/mpfb2
  cd /tmp/mpfb2/src/mpfb && rm -f /tmp/mpfb.zip && zip -qr /tmp/mpfb.zip . && ~/bl/blender --command extension install-file -r user_default -e /tmp/mpfb.zip
fi
