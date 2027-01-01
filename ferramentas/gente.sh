#!/bin/bash
# Pacote CC0 do MakeHuman (pele, roupa, cabelo), captura de movimento da CMU e Blender com MPFB
A=$(cd "$(dirname $0)"; pwd); bash $A/blender.sh mpfb > /tmp/prep.txt 2>&1 || tail -5 /tmp/prep.txt
mkdir -p ~/mh/mocap /tmp/ph; cd ~/mh
[ -d data ] || { curl -fsSL --retry 3 -o /tmp/a.zip https://files2.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip && mkdir -p data && unzip -qo /tmp/a.zip -d data; }
python3 $A/mocap.py
python3 $A/polyhaven.py /tmp/ph gente > /dev/null 2>&1
python3 -c 'import numpy, PIL' 2>/dev/null || pip install -q --break-system-packages numpy pillow; curl -fsSL -o /tmp/f.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/barlowcondensed/BarlowCondensed-ExtraBoldItalic.ttf; python3 $A/estampas.py ~/mh/data ~/mh/var /tmp/f.ttf
# "def add_mhclo_asset" /tmp/mpfb2/src/mpfb/services/humanservice.py | head -20; ls /tmp/mpfb2/src/mpfb/data/rigs/standard | head -20
~/bl/blender -b -P $A/gente.py --python-exit-code 1 -- /tmp/s > /tmp/log.txt 2>&1; grep -vE "^Fra:|^Saved|^Info|Sample |^Mem:" /tmp/log.txt | cut -c1-500 | tail -150
