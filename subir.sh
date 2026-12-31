#!/bin/bash
# junta /tmp/s/* na pasta zeca2 do ramo curta-saida sem apagar o que ja esta la (nunca forca)
U="https://x-access-token:$TOKEN@github.com/$GITHUB_REPOSITORY"
for i in 1 2 3 4 5 6 7 8; do rm -rf /tmp/o; git clone -q --depth 1 -b curta-saida "$U" /tmp/o || exit 1; mkdir -p /tmp/o/zeca2; cp -r /tmp/s/* /tmp/o/zeca2/; cd /tmp/o; git add -A zeca2; git -c user.name=robo -c user.email=robo@users.noreply.github.com commit -qm "zeca2 $1" || exit 0; git push -q origin curta-saida && exit 0; cd /; sleep $((RANDOM%9+2)); done; exit 1
