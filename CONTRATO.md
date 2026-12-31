# Núcleo Zero: contrato dos agentes
FPS em primeira pessoa, Godot 4.7.2, celular Android (renderer mobile), textos em português do Brasil. Alvo: 60 fps num celular mediano. GDScript tipado, enxuto, no estilo do código que já existe (nomes em português, sem comentários óbvios).

## Regras de trabalho
1. Você só mexe nos **seus arquivos** (lista no seu pedido). Precisa de algo em outro arquivo? Não mexa: resolva no seu módulo com os sinais e variáveis públicas, ou descreva a mudança exata no relatório final.
2. Trabalhe em `/home/claude/ag/<nome>/codigo` (cópia do repositório). Não use git push, não mexa em outras pastas, não abra subagentes. Exceção escrita no pedido.
3. Teste com `/home/claude/ag/testa.sh <nome> <modulo>` (segundos, sem imagem) e `... base` antes de terminar (tudo tem que dar OK, sem SCRIPT ERROR). Fotos: `... <modulo> fotos` (OpenGL por software, 2 a 9 minutos, há fila; no máximo 5 a 6 fotos por teste e poucas rodadas). As fotos ficam em `/home/claude/ag/<nome>/fotos`: abra com Read e olhe de verdade. Aqui as fotos usam o renderer Compatibility; no celular é o Mobile (Vulkan), então cor e brilho mudam um pouco. O registro completo fica em `/home/claude/ag/<nome>/saida.txt`.
4. Sem downloads da internet, sem instalar pacotes. Recursos: os que já existem em `/home/claude/ag/<nome>/obra` (criada no primeiro teste), feitos por código no Godot, ou gerados com Python (numpy, PIL) e guardados na sua pasta. Nada de personagem, marca, arma real com nome real ou música de terceiros.
5. Desempenho: nada de instanciar por quadro; reaproveite nós (pool); partículas CPUParticles3D com poucas unidades; luzes novas sem sombra e só por instantes; materiais compartilhados. Nada que rode por quadro em GDScript com laços grandes.
6. Honestidade: relate o que não funcionou.
7. Relatório final em até 15 linhas: o que faz, arquivos, resultado dos testes, o que ficou de fora, mudanças que pede em outros arquivos.

## Módulos
Um arquivo em `jogo/fps/mods/<nome>.gd` que `extends Node`, com `var g: Node` (o jogo). É carregado sozinho no início, antes do cenário. Um módulo pode ter ajudantes em `jogo/fps/mods/<nome>/` (pasta) e recursos em `jogo/fps/recursos/<nome>/`. Carregue recurso opcional com `ResourceLoader.exists`. Sinais: conecte em `_ready` do módulo (`g.partida_comecou.connect(...)`; nessa hora `g` já está preenchido).

Sinais de `g`: `pronto`, `lobby_abriu(lobby)`, `partida_comecou(jogador)`, `partida_acabou(venceu, resumo)`, `onda_comecou(n)`, `onda_venceu(n)`, `inimigo_nasceu(r)`, `inimigo_morreu(r)`, `item_pego(tipo)`, `ajustes_mudaram`.
Variáveis de `g`: `estado` (carregando, montando, lobby, partida, pausa, fim), `modo`, `dificuldade` (0 a 2), `onda`, `a_nascer`, `pausa_onda`, `pontos`, `abates`, `tempo`, `partida` (Node3D: tudo o que você criar durante a partida entra aqui e some sozinho no fim), `mundo`, `cenario` (`cenario.world_environment`), `vitrine`, `jogador`, `hud`, `lobby`, `mods`, `rota` (pontos andáveis), `grafo` (AStar3D), `inimigos`, `regra`. Funções: `chao(p, acima)`, `livre(p, raio)`, `proximo_passo(de, ate)`, `nascer(perto, tipo)`, `vivos()`, `terminar(venceu)`.
Sinais de `g.jogador` (reconecte a cada `partida_comecou`): `morreu`, `acertou(critico, matou, dano, ponto)`, `ferido(direcao)`, `aviso(texto)`, `disparou(arma, origem, fim)`, `recarregou(arma)`, `trocou(arma)`, `explodiu(ponto)`, `bateu(ponto, normal, alvo)`.
Tela: `g.hud.avisar(t)`, `g.hud.anunciar(t)`; desenho próprio com `g.hud.camadas.append(func(h): h.txt(...))` em `partida_comecou` (o painel é novo a cada partida; tela de 1600x720 que estica na largura; NÃO cubra botões, vida, arma e minimapa). Áreas livres: faixa do topo entre x=200 e centro-180, e à esquerda abaixo do minimapa (y 195 a 255). Posição no minimapa: `hud.no_mapa(ponto)`. Vida no centro embaixo; armas no canto de cima à direita.
Lobby: `lobby.somar_aba(chave, nome, func(l): ...)` em `lobby_abriu`; dentro, encha `l.painel` com `l._rotulo`, `l._texto`, `l._linha`, `l._bot(pai, texto, ação, ligado, pode)`, `l._medidor(nome, 0..1)`, e redesenhe com `l.abrir(chave)`.
Salvar: `Dados.extra("mod", "chave", padrao)`, `Dados.guardar("mod", "chave", valor)` e `Dados.salvar()`. JSON devolve números como float: converta.
Modos: `Dados.modos["nome"] = {nome, texto, inicio: Vector3, mira: Vector3, dono: "modulo"}`. Com `dono`, as ondas comuns ficam desligadas e seu módulo manda (`g.nascer`, `g.terminar`).

## Inimigos
Cena com raiz CharacterBody3D, registrada em `g.inimigos["tipo"] = {cena = PackedScene, peso = 0.5, desde = 2, cobra = 1}`. Contrato: `collision_layer = 3`, `collision_mask = 3`; `var dead: bool`, `var health: float`, `var rota: Callable`; sinais `exploded()` e `perdido(robo)`; funções `configurar(onda, dif)`, `cacar(jogador)`, `ferir(v) -> bool` (true se morreu), `critico(ponto) -> bool`. O `g` já põe no grupo "robos", posiciona e liga os sinais. Ao morrer: `dead = true`, desligar colisão, `exploded.emit()` uma vez, sumir depois de alguns segundos. Não ande para fora do piso; `perdido.emit(self)` se cair. Dano no jogador: `jogador.ferir(valor, origem)`. Todo ataque precisa de aviso visual ou sonoro antes (0,4 s ou mais) e chance de desviar. PackedScene pode ser montada por código: crie o nó, `owner` dos filhos, `pack`, ou um `.tscn` escrito à mão.
Física: camada 1 cenário, 2 personagens, 3 só jogador (valores 1, 2, 4).

## Testar
`func testar(t) -> void` no módulo: `await t.partida(modo, dif)` devolve o jogador, `await t.arena(tipo, distancia)` põe jogador e inimigo frente a frente com visão livre, `t.mirar(r)`, `await t.seg(s)`, `await t.quadros(n)`, `t.confere("nome", condicao)`, `await t.foto("nome")`. Confira o que importa para quem joga, não só que o nó existe.

## Mapas
O modo pode ter `mapa = "nome_do_modulo"`. O módulo tem `func montar() -> Node3D` (devolve a raiz, com WorldEnvironment e luz próprios; é liberada na volta ao lobby), `var rota: Array[Vector3]` e `var grafo: AStar3D` preenchidos por `montar()`, e `var bases := [Vector3, Vector3]` (centro da base de cada time). O reator sai da árvore enquanto o mapa está em uso; `g.mapa` e `g.mapa_no` apontam para o mapa atual (null no reator). `cenario` continua existindo, mas fora da árvore.
