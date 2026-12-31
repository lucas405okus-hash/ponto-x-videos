#!/bin/bash
J=$1; P=$1; SO=; case $J in p1off) P=p1; SO=off;; p1on) P=p1; SO=on;; p9w) P=p9; SOG=w; export SOG;; p9a) P=p9; SOG=rm; export SOG;; p9p) P=p9;; esac; export SO; O=/tmp/s; mkdir -p $O ~/bl; set -a; source ep2.env; case $P in p1|p6|p9|p9x) POSE=pe;; esac; [ $P = p6 ] && MAO=2; [[ $J = p1* || $J = p9* ]] && { AMOSTRAS=40; RUIDO=.045; }; [ $J = p9p ] && { ESCALA=33; AMOSTRAS=16; RUIDO=.1; PREVIA=1; FIOS_CAB=220000; FIOS_CORPO=200000; QUALI=0.8; }; set +a; exec > >(tee $O/$J.txt) 2>&1
sudo apt-get update -q >/dev/null; sudo apt-get install -yq libsm6 libxi6 libxkbcommon0 libgl1 libegl1 libxxf86vm1 libxfixes3 >/dev/null 2>&1
[ -x ~/bl/blender ] || for v in 4.5.4 4.5.3 4.5.0; do curl -fsSL --retry 5 --retry-all-errors --retry-delay 8 "https://download.blender.org/release/Blender4.5/blender-$v-linux-x64.tar.xz" | tar -xJ -C ~/bl --strip-components=1 && break; done
pip install -q numpy scipy scikit-image pillow 2>&1 | tail -1
python3 poly.py; python3 flor.py; python3 sil.py; python3 gente.py /tmp/g.npz; python3 zeca.py /tmp/z.npz $QUALI $FIOS_CAB $FIOS_CORPO
~/bl/blender -b -P cena.py --python-exit-code 1 -- $P $O > /tmp/b.txt 2>&1 || { echo FALHOU; grep -B3 -A12 -E "Traceback|Error" /tmp/b.txt | head -60; }
grep -E "^FEITO|^TEMPO|AVISO|FALTA" /tmp/b.txt
grep -q "^TEMPO" /tmp/b.txt || { echo SEMRENDER; grep -vE "^Fra:" /tmp/b.txt | tail -30; }
python3 pos.py $O; rm -f $O/lixo_*; ls $O | wc -l
