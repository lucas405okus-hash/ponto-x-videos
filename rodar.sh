#!/bin/bash
# uso: rodar.sh cena [cena...]  -> /tmp/s/ep1/<cena>_<pose>.png
O=/tmp/w; S=/tmp/s; mkdir -p $O $S/ep1 ~/bl; set -a; source juca.env; set +a; T0=$SECONDS
sudo apt-get update -q >/dev/null; sudo apt-get install -yq libsm6 libxi6 libxkbcommon0 libgl1 libegl1 libxxf86vm1 libxfixes3 >/dev/null 2>&1
[ -x ~/bl/blender ] || for v in 4.5.4 4.5.3 4.5.0; do curl -fsSL --retry 5 --retry-all-errors --retry-delay 8 "https://download.blender.org/release/Blender4.5/blender-$v-linux-x64.tar.xz" | tar -xJ -C ~/bl --strip-components=1 && break; done
pip install -q numpy scipy scikit-image pillow 2>&1 | tail -1
r(){ # cena pose modo variaveis...
  local c=$1 p=$2 m=$3; shift 3
  env CENA=$c "$@" python3 juca.py /tmp/j.npz >/dev/null || exit 1
  ~/bl/blender -b --python-exit-code 1 -P cena_juca.py -- $c $p $m $O > /tmp/b.txt 2>&1 || { echo FALHOU $c $p; tail -30 /tmp/b.txt; exit 1; }
  grep TEMPO /tmp/b.txt; python3 pos.py ${c}_$p $O || exit 1; }
for c in "$@"; do
  case $c in
    close)  B=();;
    boteco) B=();;
    calado) B=(GAZE=lado YAW=30 ROLL=8);;
    mao)    B=(OLHO=arregalado SOB=.12);;
    vazio)  B=();;
    dedura) B=(YAW=4 PITCH=11 ROLL=-9);;
  esac
  r $c m0 full "${B[@]}"
  if [ $c != vazio ]; then r $c m1 boca "${B[@]}" BOCA=.55; r $c m2 boca "${B[@]}" BOCA=1; fi
  case $c in
    close|dedura) r $c pisca olhos "${B[@]}" OLHO=fechado; r $c sob olhos "${B[@]}" OLHO=alto SOB=.11;;
    boteco) r $c pisca olhos OLHO=fechado;;
    calado) r $c pisca olhos "${B[@]}" OLHO=fechado; r $c olha olhos "${B[@]}" GAZE=camera;;
    mao)    r $c mao layer "${B[@]}";;
    vazio)  r $c pol layer;;
  esac
  [ $c = dedura ] && r $c vira full YAW=-40 PITCH=4 ROLL=6 GAZE=lado
  cp $O/${c}_nevoa_*.png $O/ep1/${c}_*.png $S/ep1/
  for f in $O/${c}_*.box; do [ -e $f ] && cp $f $S/ep1/; done
done
echo "MAQUINA $* $((SECONDS-T0)) s" | tee "$S/ep1/tempo_$1.txt"
