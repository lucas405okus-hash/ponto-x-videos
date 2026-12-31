# Núcleo Zero (Godot)
| Etapa | Leia |
|---|---|
| qualquer mudança | CONTRATO.md |
| um módulo | só jogo/fps/mods/<nome>.gd e a pasta dele |
| desempenho | docs/DESEMPENHO.md |
| gerar APK | .github/workflows/jogo.yml |

Não abra os outros módulos: fale com eles pelos sinais do CONTRATO.md.

## Regras de economia (valem em todo projeto)
1. Leia só este arquivo e os que a tabela indicar para a sua etapa. Não varra o repositório.
2. Antes de escrever: precisa existir? já existe aqui? dá para fazer com uma linha ou com o que já está instalado? Só então escreva, o mínimo que funciona. Nunca corte validação, segurança, tratamento de erro nem teste.
3. Mudou algo pequeno? Refaça e confira só aquilo.
4. Quem planeja e confere é o modelo principal; construção vai para Sonnet; tarefa miúda e repetitiva vai para Haiku. Um ou dois ajudantes por vez.
5. Relatório de ajudante: até 10 linhas, sem colar código nem registro.


## Vestiário, skins, roupa solta e editor de HUD
- `mods/vestiario.gd`: sala (aba "operador"), giro com o dedo no lobby, compra e uso das skins; `mods/vestiario/editor_hud.gd` estende o hud.gd e grava `Dados.extra("hud","lugares")` = {botão: [x, y, escala]} em fração da área segura, e `opaco`.
- `mods/personagens.gd`: `SKINS`, `criar(nome, skin)`, `expor()` (desconta a exposição do mapa: sem isso a cor estoura). Texturas `<nome>_<skin>.png` saem de `ferramentas/personagens/skins.py`.
- `mods/personagens/roupas.gd`: capa, sobretudo, saia e cachecol feitos na hora, com SpringBoneSimulator3D. Skin nova = uma linha em SKINS + uma paleta no skins.py.
- Teste com foto: esperar sem desenhar (`_esperar`), senão demora 10 minutos.
- Vale: um clima só ("dia"), céu gerado por `ferramentas/vale/ceu.py`; o brilho na tela e a luz que o céu joga no mapa são separados em `ceu.gdshader`.
