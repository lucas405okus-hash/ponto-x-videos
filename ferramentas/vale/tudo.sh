#!/bin/bash
# tudo.sh <raiz de trabalho>: refaz os recursos do Vale a partir de bruto/ (saída do Actions), tps_npz/ e obra/
set -e; A=$1; F=$(cd "$(dirname "$0")" && pwd); export RECURSOS=$F/../../jogo/fps/recursos/vale TPS=$A/obra/level; mkdir -p $A/trab
[ -d $A/tps_npz ] || python3 $F/tps.py $TPS $A/tps_npz > /dev/null
[ "$2" = mapa ] || { python3 $F/texturas.py $A/bruto $RECURSOS > /dev/null; python3 $F/atlas.py $A/bruto $RECURSOS $A/trab > /dev/null; python3 $F/leve.py $A/tps_npz $A/trab; $A/ferr/g.sh $F/simplifica.gd $A/trab/tps_cheio $A/trab/tps_leve.json $F/leitor.gd | grep ERROR || true; python3 $F/leve.py $A/tps_npz $A/trab volta > /dev/null; }
bash $F/monta.sh $A 1
