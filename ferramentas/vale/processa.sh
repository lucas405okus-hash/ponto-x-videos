#!/bin/bash
# roda no Actions as etapas escritas em etapas.txt: pecas, capturas, arvores (impostores), galhos, texturas
F=ferramentas/vale; M=/tmp/ph/modelos; S=/tmp/saida; B=/tmp/b/blender; E=" $(tr '\n' ' ' < $F/etapas.txt) "
fil() { grep -E "ASSOU|CAPTUROU|AVISO|Error" | grep -vE "^Fra:|^Saved|^Time" >> $S/registro.txt; }
export F M S B; export -f fil
python3 -c "
import sys; sys.path.insert(0,'$F'); from lista import *; e='$E'.split()
if 'galhos' in e: [print('galhos', c) for c in ARVORES]
if 'pecas' in e: [print('assa', *m) for m in MODELOS]
if 'capturas' in e: [print('captura', c, 640, 1, 'cima') for c in CAPTURAS]" > /tmp/fila.txt
xargs -P 4 -L 1 bash -c 'case $0 in assa) timeout 1500 $B -b -t 1 -P $F/assa.py -- $M $S/pecas "$@" 2>&1 | fil;; galhos) timeout 2400 python3 $F/galhos.py $M $S/galhos "$@" 2>&1 | tail -9 >> $S/registro.txt;; *) timeout 1800 $B -b -t 1 -P $F/captura.py -- $M $S/capturas "$@" 2>&1 | fil;; esac' < /tmp/fila.txt
case "$E" in *" arvores "*) for a in fir_tree_01 pine_tree_01; do timeout 2400 $B -b -P $F/captura.py -- $M $S/capturas $a 1024 8 2>&1 | fil; done;; esac
[ -d /tmp/ph/texturas ] && cp -r /tmp/ph/texturas /tmp/ph/ceus $S/
find $S -name '*.png' -path '*pecas*' -exec sh -c 'python3 -c "
import sys; from PIL import Image
for a in sys.argv[1:]: Image.open(a).convert(\"RGB\").save(a[:-3]+\"jpg\",quality=93)" "$@" && rm "$@"' _ {} +
du -sh $S/* >> $S/registro.txt; tail -c 2500 $S/registro.txt
