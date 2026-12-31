#!/bin/bash
P=$1; O=/tmp/s; mkdir -p $O ~/bl; set -a; source juca.env; set +a; exec > >(tee $O/$P.txt) 2>&1; T0=$SECONDS
sudo apt-get update -q >/dev/null; sudo apt-get install -yq libsm6 libxi6 libxkbcommon0 libgl1 libegl1 libxxf86vm1 libxfixes3 >/dev/null 2>&1
[ -x ~/bl/blender ] || for v in 4.5.4 4.5.3 4.5.0; do curl -fsSL --retry 5 --retry-all-errors --retry-delay 8 "https://download.blender.org/release/Blender4.5/blender-$v-linux-x64.tar.xz" | tar -xJ -C ~/bl --strip-components=1 && break; done
pip install -q numpy scipy scikit-image pillow 2>&1 | tail -1
python3 juca.py /tmp/j.npz || exit 1
~/bl/blender -b -P cena_juca.py --python-exit-code 1 -- $P $O > /tmp/b.txt 2>&1 || { echo FALHOU; tail -30 /tmp/b.txt; exit 1; }; grep -E "TEMPO|Error|Warning" /tmp/b.txt | tail -8; grep "^Fra:" /tmp/b.txt | tail -1
python3 pos.py $P $O; echo "MAQUINA $P $((SECONDS-T0)) s"
