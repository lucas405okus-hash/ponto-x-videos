#!/bin/bash
# monta.sh <raiz de trabalho> [semente]: gera o mapa e copia os recursos para o jogo (precisa de bruto/, trab/ e obra/)
set -e; A=$1; N=${2:-1}; F=$(cd "$(dirname "$0")" && pwd)
python3 $F/gerar.py $A/trab $N; python3 -c "
import sys, numpy as np; sys.path.insert(0,'$F'); from pacote import grava; d=np.load('$A/trab/plantas.npz'); grava('$A/trab/plantas', {k:d[k] for k in d})"
mkdir -p $A/obra/fps/recursos/vale; $A/ferr/g.sh $F/empacota.gd $A/trab $N $F/leitor.gd | grep -E "MAPA|PLANTAS|ERROR"
R=$F/../../jogo/fps/recursos/vale; cp $A/obra/fps/recursos/vale/{mapa_$N,plantas}.res $R/; python3 -c "
import sys; sys.argv=['x','$A/bruto','$R']; sys.path.insert(0,'$F'); from texturas import imp; import shutil; shutil.copy('$A/trab/mascara_$N.png','$R/'); imp('mascara_$N.png', **{'compress/mode':0,'compress/lossy_quality':.9})"; python3 -c "
import sys; sys.argv=['x','$A/bruto','$R']; sys.path.insert(0,'$F'); from texturas import imp; import shutil; shutil.copy('$A/trab/onda.png','$R/'); imp('onda.png', **{'compress/mode':0,'compress/normal_map':0})"; ls -la $R/*.res $R/mascara* | cut -c24-; du -sm $R
