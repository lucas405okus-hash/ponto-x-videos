# Vídeos diários do Instagram (@pontox_001)

Três vídeos por dia (10h, 14h, 18h, Brasília), com dicas de vídeo com IA que levam ao curso.

1. Escreva os vídeos novos em `videos.py`, com `v(data, hora, cor, legenda, falas...)`, e envie para o ramo `dicas`.
2. O GitHub narra (voz brasileira pf_dora), renderiza e publica em `gh-pages/v/`, com a legenda em `v/agenda.json`.

## Regras do conteúdo
- 5 ou 6 falas, 18 a 30 segundos. A primeira fala é o gancho, até 14 palavras. A última é uma pergunta fácil de responder.
- Português do Brasil, frases curtas, números por extenso na fala. Palavra estrangeira difícil: evite.
- Uma dica útil e verdadeira por vídeo, sem repetir as que já existem no arquivo.
- Nada de promessa de ganho, depoimento ou número inventado, notícia, preço, marca de terceiros além de Instagram, TikTok e YouTube, pessoa real ou música famosa.
- Não prometa mandar mensagem para quem comentar. "Curso completo no link da bio" no máximo em um vídeo por dia, e só na legenda.
- Cores da abertura: azul, roxo, coral, verde. Varie.

## Modelos
`capa(texto, faixa, "triste"?)` `lista(título, [até 4], 1 certo ou 0 errado)` `passos(título, [até 4])` `antes(a, b, rótulo a, rótulo b)` `pedido(texto do prompt, rótulo?)` `frase(texto, apoio)` `celular(legenda, faixa, altura 0 a 1)` `curva(1 boa ou 0 ruim, título)` `rostos(1 iguais ou 0 diferentes, título)` `redes(título, [3])` `relogio(título, [3 horas])` `equipe(título, [5])` `coment(nome, comentário, resposta)` `pergunta(texto, [até 3 opções]?)`

Prévia sem voz: precisa de `audio/<id>/NN.wav` e `conferencia.json`; veja `render.py <id> --fotos`.
Para refazer um vídeo já publicado, escreva o id em `refazer.txt` (apague depois).
