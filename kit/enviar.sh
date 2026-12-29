#!/bin/bash
# Coloca tudo que está em fila/*.mp4 (e legendas) no ramo "saida", sem histórico, para o Instagram buscar.
set -e
cd "$(dirname "$0")/.."
export GIT_INDEX_FILE=$(mktemp -u)
for f in fila/*.mp4 fila/*.json; do [ -f "$f" ] && git update-index --add --cacheinfo 100644,$(git hash-object -w "$f"),$(basename "$f"); done
c=$(git commit-tree $(git write-tree) -m "Vídeos na fila

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01U2hMscKCEFkEa8Xs1rCEYw")
rm -f "$GIT_INDEX_FILE"; unset GIT_INDEX_FILE
git push -q -f origin $c:refs/heads/saida
for f in fila/*.mp4; do echo "https://raw.githubusercontent.com/lucas405okus-hash/ponto-x-videos/saida/$(basename "$f")"; done
