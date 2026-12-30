#!/bin/bash
# manda registros e fotos para o ramo fps-fotos
rm -rf /tmp/f && mkdir /tmp/f && cp ~/.local/share/godot/app_userdata/*/*.png /tmp/f/ 2>/dev/null
cp /tmp/teste.txt /tmp/fotos.txt /tmp/importa.txt /tmp/importa2.txt /tmp/f/ 2>/dev/null; ls -la /tmp/ph > /tmp/f/modelos.txt; ls -la /tmp/obra/.godot/imported 2>/dev/null | wc -l > /tmp/f/importados.txt
cd /tmp/f && git init -q -b fps-fotos && git add -A && git -c user.name=robo -c user.email=robo@users.noreply.github.com commit -q -m "Teste do jogo" && git push -q -f "https://x-access-token:$TOKEN@github.com/$GITHUB_REPOSITORY" fps-fotos
# modelos já tratados (Poly Haven, CC0; armas, MIT) para testar em outra máquina
if [ "$1" = modelos ]; then rm -rf /tmp/m && mkdir /tmp/m && cp /tmp/ph/*.* /tmp/m/ && cd /tmp/m && git init -q -b fps-modelos && git add -A && git -c user.name=robo -c user.email=robo@users.noreply.github.com commit -q -m "Modelos tratados" && git push -q -f "https://x-access-token:$TOKEN@github.com/$GITHUB_REPOSITORY" fps-modelos; fi
