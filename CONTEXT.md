# A Lista (racha, Godot)
| Etapa | Leia |
|---|---|
| carro | ferramentas/carros.py |
| cenário e gente | ferramentas/cenario.py |
| jogo | jogo/jogo.gd (fluxo, batida, replay), carro.gd, mundo.gd |
| encontro a pé (RP), diálogos, polícia | jogo/rp.gd, jogo/pessoa.gd |
| APK | .github/workflows/jogo.yml |

Ramos: `racha` (código), `racha-modelos` (GLB, texturas e fotos do Blender), `racha-fotos` (registro e fotos do jogo). Mudança em `ferramentas/` refaz os modelos.

Depois que `modelos.yml` terminar, rode `jogo.yml` com um envio em `jogo/` ou no próprio workflow.

## Atualização 2027-01-01 (gente, direção, interface)
- Pessoas: `ferramentas/gente.py` + `estampas.py` + `encolhe.py` (robô `gente.yml`, saída no ramo `racha-gente`); no jogo ficam em `jogo/gente/` (baixadas pelo robô, fora do git). `pessoa.gd` toca os movimentos e `mundo.gd` `povo()` monta a plateia (perto animada, longe congelada).
- `rp.gd`: `dir` é o carro na direção livre (`modo` chega ou foge); conversas em `fala()` como legenda. `RP.MODELO` liga nome a personagem.
- Sons de motor e batida: `ferramentas/sons.py jogo/sons`. Demais sons ainda são os antigos.
- Cores da interface: `CLARO` e `SINAL` em `jogo.gd`; verde só no mostrador de giro.
