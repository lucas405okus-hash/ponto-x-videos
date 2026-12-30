#!/bin/bash
# publica.sh <pasta>: manda o resultado para o ramo fps-vale-saida (só o último fica)
cd "$1" && rm -rf .git && git init -q -b fps-vale-saida && git add -A && git -c user.name=robo -c user.email=robo@users.noreply.github.com commit -q -m "Saída do Vale" && git push -q -f "https://x-access-token:$TOKEN@github.com/$GITHUB_REPOSITORY" fps-vale-saida
