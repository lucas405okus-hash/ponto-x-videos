# Vale: desempenho
Medido com `RenderingServer.get_rendering_info` em 8 vistas na altura do jogador (inclui arma, mãos e a passada de sombra), no renderer Compatibility por software. **Não foi medido em celular**: fps e tempo de carga no aparelho estão por conferir.

| Nível | Triângulos (menor a maior das 8 vistas) | Meta | Desenhos (maior) | Meta |
|---|---|---|---|---|
| Leve | 155 a 183 mil | 120 mil (não cumprida) | 99 | 90 (não cumprida) |
| Médio | 297 a 393 mil | 250 mil (não cumprida) | 150 | 160 (cumprida) |
| Alto | 548 a 699 mil | 500 mil (não cumprida) | 211 | 260 (cumprida) |

Só a arma e as mãos são cerca de 32 mil triângulos e 3 desenhos em todos os níveis.

## Do primeiro mapa montado ao atual (pior vista)
| Nível | Antes | Depois |
|---|---|---|
| Leve | 372 mil / 199 | 183 mil / 99 |
| Médio | 662 mil / 302 | 393 mil / 150 |
| Alto | 1.049 mil / 480 | 699 mil / 211 |

## Cada técnica, desligada sozinha (Alto, trilha norte; tudo ligado = 683 mil / 213)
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
