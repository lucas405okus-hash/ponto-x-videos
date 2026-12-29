const VIDEOS={'1.1':{arquivo:'aula-01-01.mp4',tempo:'1:39',tarefa:'Escreva o tema do seu canal e quantos vídeos você quer por dia. Você vai usar isso no seu primeiro pedido.'}};
const MODULOS=[
{nome:'Ferramentas',aulas:['O que cada ferramenta faz','Grátis ou paga: qual escolher','Criar as contas do jeito certo']},
{nome:'Conectar as redes',aulas:['Preparar cada conta para receber postagem','Ligar as contas à IA','Fazer a primeira postagem de teste']},
{nome:'O pedido para a IA',aulas:['Dizer o tema e o estilo dos vídeos','Dizer quantos por dia e em quais horários','As regras que a IA precisa seguir']},
{nome:'Prompts de roteiro',aulas:['O gancho dos 3 primeiros segundos','A história em três partes','Mandar a IA revisar o próprio texto']},
{nome:'Prompts de imagem e vídeo',aulas:['Criar o personagem','Manter o mesmo rosto em todas as cenas','Dar movimento às imagens']},
{nome:'Voz, legenda e montagem',aulas:['Gerar a narração','Legenda no tempo da fala','Montar, exportar e conferir']},
{nome:'Ligar a automação',aulas:['Agendar a tarefa que se repete','Conferir antes de ir ao ar','O que fazer quando falha']},
{nome:'Acompanhar e melhorar',aulas:['Responder comentários com a IA','Ler os números que importam','Ajustar o pedido com o que funcionou']}];
const PROMPTS=[
{nome:'O pedido principal',texto:`Você vai cuidar do meu canal de vídeos curtos.

Tema: [historinhas de dorama]
Público: [quem você quer alcançar]
Quantidade: [3] vídeos por dia
Horários: [10h, 14h e 18h], horário de Brasília
Redes: [Instagram, TikTok e YouTube]
Duração: [30 a 45 segundos], na vertical

Para cada vídeo, escreva o gancho e o roteiro, crie as cenas, a narração e a legenda, e confira tudo antes de terminar.

Regras:
- Não use marcas, músicas ou personagens de outras pessoas.
- Não invente fatos nem depoimentos.
- Avise que foi feito com IA quando a rede pedir.
- Na primeira semana, me mostre cada vídeo antes de postar.

Antes de começar, me diga o que falta para você conseguir fazer isso.`},
{nome:'Gancho dos 3 primeiros segundos',texto:`Escreva 10 ganchos para um vídeo curto sobre [tema].
Cada gancho deve ter no máximo 12 palavras, criar uma pergunta na cabeça de quem assiste e prometer só o que o vídeo entrega.
Depois, escolha os 3 melhores e explique o motivo em uma frase.`},
{nome:'História em três partes',texto:`Crie uma história de [estilo] em três partes, para três vídeos de até 45 segundos.
Parte 1: apresente o personagem e termine com um mistério.
Parte 2: aumente o problema e termine com uma virada.
Parte 3: resolva o mistério e feche a história.
Use frases curtas, fáceis de falar em voz alta.`}];
const FERRAMENTAS=[
['Claude','Comanda tudo: conversa, escreve e chama as outras ferramentas.','Conversa e conectores, com limite de uso.','US$ 20 por mês, com mais uso e tarefas agendadas.'],
['Windsor.ai','Liga suas redes à IA.','1 conta, depois de 30 dias de teste.','US$ 23 por mês, ou US$ 19 no plano anual, com 3 redes.'],
['Buffer','Agenda postagens sem usar IA.','3 canais, com 10 postagens na fila de cada um.','Mais canais e fila maior.'],
['Kling','Transforma imagem em vídeo.','Com marca d’água e só para uso pessoal.','A partir de cerca de US$ 10 por mês, com uso comercial.'],
['ElevenLabs','Gera a narração.','Cerca de 10 minutos por mês, sem uso comercial.','A partir de US$ 6 por mês, com licença comercial.'],
['CapCut','Monta o vídeo e a legenda.','Edição básica.','R$ 87,90 por mês no site, com legenda automática.']];
