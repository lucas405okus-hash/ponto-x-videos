#!/bin/bash
# roda no Actions: assa, captura e analisa tudo o que está em lista.py
F=ferramentas/vale; M=/tmp/ph/modelos; S=/tmp/saida; B=/tmp/b/blender
fil() { grep -E "ASSOU|CAPTUROU|AVISO|ARVORE|PRIM|Error" -A1 | grep -vE "^--|^Fra:|^Saved|^Time" >> $S/registro.txt; }
for a in fir_tree_01 pine_tree_01; do timeout 1500 python3 $F/analisa.py $M $S/arvores $a 2>&1 | tail -12 >> $S/registro.txt; done
python3 -c "
import sys; sys.path.insert(0,'$F'); from lista import *
for m in MODELOS: print('assa', *m)
for c in CAPTURAS: print('captura', c, 640, 1, 'cima')" > /tmp/fila.txt
export F M S B; export -f fil
xargs -P 4 -L 1 bash -c 'if [ $0 = assa ]; then timeout 1500 $B -b -t 1 -P $F/assa.py -- $M $S/pecas "$@" 2>&1 | fil; else timeout 1800 $B -b -t 1 -P $F/captura.py -- $M $S/capturas "$@" 2>&1 | fil; fi' < /tmp/fila.txt
timeout 2400 $B -b -P $F/captura.py -- $M $S/capturas fir_tree_01 1024 8 2>&1 | fil
timeout 2400 $B -b -P $F/captura.py -- $M $S/capturas pine_tree_01 1024 8 2>&1 | fil
cp -r /tmp/ph/texturas /tmp/ph/ceus $S/; find $S -name '*.png' -path '*pecas*' -exec sh -c 'python3 -c "
import sys; from PIL import Image
for a in sys.argv[1:]: Image.open(a).convert(\"RGB\").save(a[:-3]+\"jpg\",quality=93)" "$@" && rm "$@"' _ {} +
du -sh $S/* >> $S/registro.txt; tail -c 3000 $S/registro.txt
