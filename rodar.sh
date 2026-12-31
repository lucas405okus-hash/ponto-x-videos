#!/bin/bash
P=$1; O=/tmp/s; mkdir -p $O ~/bl; set -a; source qualidade.env; case $P in teste*|close|portao) ;; *) source ep1.env; [ $P = rabo ] && { ESCALA=67; AMOSTRAS=18; RUIDO=.08; RABO_N=12; } ;; esac; case $P in chegou|rabo) POSE=pe;; chuva) MOLHADO=1;; abraco) MAO=1;; esac; set +a; exec > >(tee $O/$P.txt) 2>&1
sudo apt-get update -q >/dev/null; sudo apt-get install -yq libsm6 libxi6 libxkbcommon0 libgl1 libegl1 libxxf86vm1 libxfixes3 >/dev/null 2>&1
[ -x ~/bl/blender ] || for v in 4.5.4 4.5.3 4.5.0; do curl -fsSL --retry 5 --retry-all-errors --retry-delay 8 "https://download.blender.org/release/Blender4.5/blender-$v-linux-x64.tar.xz" | tar -xJ -C ~/bl --strip-components=1 && break; done
pip install -q numpy scipy scikit-image pillow 2>&1 | tail -1
python3 poly.py; python3 flor.py; [[ $P = chegou || $P = rabo ]] && python3 zeca.py /tmp/pe.npz; case $P in teste*) FIOS_CAB=380000; FIOS_CORPO=220000; AMOSTRAS=$AMOSTRAS_T; RUIDO=.08;; esac
python3 zeca.py /tmp/z.npz $QUALI $FIOS_CAB $FIOS_CORPO
~/bl/blender -b -P cena.py --python-exit-code 1 -- $P $O > /tmp/b.txt 2>&1 || echo FALHOU; grep -vE "^Fra:|^Saved|^ Time" /tmp/b.txt | grep -v '^$' | tail -12; grep "^Fra:" /tmp/b.txt | tail -1
case $P in teste*|rabo) for f in $O/[qr]*_cru.png; do b=$(basename $f _cru.png); python3 pos.py $b $O; done; rm -f $O/*_cru.png $O/nev_*; echo;; *) python3 pos.py $P $O;; esac; ls $O | head -5
