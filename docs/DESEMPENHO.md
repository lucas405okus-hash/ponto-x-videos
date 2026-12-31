# Vale: desempenho
Medido com `RenderingServer.get_rendering_info` em 8 vistas na altura do jogador (inclui arma, mãos e a passada de sombra), no renderer Compatibility por software. **Não foi medido em celular**: fps e tempo de carga no aparelho estão por conferir.

| Nível | Triângulos (menor a maior das 8 vistas) | Meta | Desenhos (maior) | Meta |
|---|---|---|---|---|
| Leve | 100 a 117 mil | 120 mil (cumprida) | 89 | 90 (cumprida) |
| Médio | 166 a 247 mil | 250 mil (cumprida) | 132 | 160 (cumprida) |
| Alto | 351 a 496 mil | 500 mil (cumprida) | 186 | 260 (cumprida) |

A folga é pequena na pior vista (trilha norte). Peça nova no mapa: medir de novo.

## O que fechou a conta (31/12/2026)
- **Sombra com cópia leve**: contêineres, caixas e pedras projetam a sombra por uma malha de cerca de um quarto do peso. Era o maior gasto do Alto.
- **Leve e Médio usam a metade** dessas peças. As malhas juntadas têm 40 a 60 m, então o jogador está quase sempre dentro delas e o LOD automático não entrava.
- **Pedra** tem redução própria (`ferramentas/vale/leves.gd`): o simplificador comum sumia com pedras inteiras que servem de cobertura. **Construção fica completa**: perdia batente e janela.
- **Braços e armas**: braços de 20 mil para 10 mil (5 mil no Leve); arma pela metade no Leve e no Médio.
- **Grupos de plantas somem pelo tamanho real** de cada grupo, não por um raio fixo.
- Custo visual: o Leve mostra menos arbustos e troca a árvore pelo cartão mais perto. Médio e Alto ficaram quase iguais (fotos em `previews/vale-antes-depois.jpg`).

Refazer as versões leves (depois de mudar o mapa ou as armas): `godot --headless --path . --script ferramentas/vale/leves.gd`.

## Do primeiro mapa montado ao atual (pior vista)
| Nível | Primeiro | 30/12 | Agora |
|---|---|---|---|
| Leve | 372 mil / 199 | 183 mil / 99 | 117 mil / 89 |
| Médio | 662 mil / 302 | 393 mil / 150 | 247 mil / 132 |
| Alto | 1.049 mil / 480 | 699 mil / 211 | 496 mil / 186 |

## Cada técnica, desligada sozinha (medido em 30/12, antes das versões leves; Alto, trilha norte; tudo ligado = 683 mil / 213)
| Técnica | Sem ela |
|---|---|
| LOD automático das malhas | 755 mil / 213 |
| LOD das árvores (perto, simples, impostor) | 784 mil / 247 |
| Sombra feita com a árvore simples | 782 mil / 242 |
| Limite de distância do mato | 709 mil / 237 |
| Oclusão (construções, contêineres e morros) | 683 mil / 213: **nenhum ganho nesta vista** |
| MultiMesh | 15.550 plantas em 362 nós, em vez de uma chamada por planta |

Outras: peças fixas juntas por quadra e material; atlas únicos (kit, pedra, folha, contêineres) e matriz de texturas para as construções; atributos de vértice comprimidos; oclusão do céu e sombra do sol assadas no terreno (é a sombra do Leve e a de longe nos outros); luz das luminárias assada no vértice; terreno com 4/8/9 leituras de textura.

Montagem: cerca de 0,1 s no computador de teste sem imagem, com tudo pré-calculado. Recursos: cerca de 40 MB na pasta.
Refazer as medidas: `--teste=vale --fotos --so-fotos` (somar `--partes` ou `--tecnicas`).
