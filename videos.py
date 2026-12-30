"""Vídeos do Instagram: v(data, hora 10/14/18, cor da abertura, legenda do post, (fala, modelo, dados...), ...)
Cores: azul roxo coral verde. Modelos em modelos.js. Regras no README."""
V={}
def v(data,hora,cor,legenda,*f): V[f"{data}-{hora}"]={"cor":cor,"legenda":legenda,"falas":[{"t":x[0],"c":list(x[1:])} for x in f]}
BIO="\n\nCurso completo no link da bio."
T="\n\n#inteligenciaartificial #videocomia #criadordeconteudo"
v("2026-12-31",10,"coral","Sua legenda está no lugar certo? Confere no seu último vídeo e me conta."+T,
("Sua legenda pode estar escondida, e você nem percebeu.","capa","Sua legenda sumiu","e você nem viu","triste"),
("Embaixo da tela ficam o nome do perfil e a descrição. Eles cobrem o texto.","celular","Sua legenda","Coberta pela descrição",.93),
("Do lado direito ficam os botões. No topo, a barra do aplicativo.","lista","Lugares ruins",["Embaixo","Lado direito","Topo"],0),
("O lugar mais seguro é no meio, um pouco abaixo do centro.","celular","Aqui dá para ler","No meio funciona",.58),
("E usa poucas palavras por vez, com letra grande e fundo escuro.","lista","Legenda boa",["2 a 4 palavras","Letra grande","Fundo escuro"],1),
("Olha seu último vídeo agora. A legenda estava no lugar certo?","pergunta","Estava no lugar certo?",["Sim","Não"]))
v("2026-12-31",14,"roxo","O começo decide quase tudo. Qual foi a primeira frase do seu último vídeo?"+BIO+T,
("Seu vídeo perde gente antes de você terminar o bom dia.","capa","Bom dia?","a pessoa já saiu","triste"),
("Quando o começo é lento, a linha de quem assiste despenca.","curva",0,"Começo lento"),
("Quando o começo prende, muita gente fica até o fim.","curva",1,"Começo que prende"),
("Então corta a apresentação. Nada de oi, gente, e nada de hoje eu vou falar.","lista","Corta isso",["Oi, gente!","Hoje eu vou falar","Me segue aí"],0),
("Começa direto no problema de quem está assistindo.","antes","Oi, hoje vou falar de pão","Seu pão murcha por causa disto"),
("Qual foi a primeira frase do seu último vídeo? Escreve aqui.","pergunta","Qual foi sua primeira frase?"))
v("2026-12-31",18,"azul","Salva este pedido para criar uma história em 3 partes 👆"+T,
("Salva este pedido. Ele cria uma história em três partes.","capa","História em 3 partes","salva este pedido"),
("Primeiro, você pede a história, e diz o estilo dela.","pedido","Crie uma história de [estilo] em 3 partes, com até 45 segundos cada."),
("A parte um termina num mistério. A dois piora o problema. A três resolve.","pedido","Crie uma história de [estilo] em 3 partes, com até 45 segundos cada.\nParte 1: termine com um mistério.\nParte 2: piore o problema.\nParte 3: resolva e feche."),
("E pede frases curtas, fáceis de falar em voz alta.","pedido","Crie uma história de [estilo] em 3 partes, com até 45 segundos cada.\nParte 1: termine com um mistério.\nParte 2: piore o problema.\nParte 3: resolva e feche.\nUse frases curtas, fáceis de falar em voz alta."),
("Posta as três no mesmo dia, em horários diferentes.","relogio","No mesmo dia",[10,14,18]),
("Que estilo você escolheria? Romance, suspense ou comédia?","pergunta","Qual estilo?",["Romance","Suspense","Comédia"]))
v("2027-01-01",10,"roxo","Um vídeo com IA é trabalho de equipe. Qual dessas funções te dá mais trabalho?"+BIO+T,
("Um vídeo com inteligência artificial tem cinco funcionários.","capa","5 funcionários","num vídeo só"),
("Um comanda, um faz as cenas, um narra, um monta, e o último posta.","equipe","Quem faz o quê",["Comanda","Cenas","Voz","Monta","Posta"]),
("Se um deles trava, o vídeo inteiro para. Por isso, testa cada parte separada.","frase","Um trava, tudo para","Teste cada parte"),
("Começa pelo texto. Depois a voz, as cenas, e só no fim a montagem.","passos","Nesta ordem",["Texto","Voz","Cenas","Montagem"]),
("Qual dessas partes te dá mais trabalho hoje?","pergunta","Qual dá mais trabalho?",["Texto","Voz","Cenas"]))
v("2027-01-01",14,"coral","Seu personagem muda de rosto em cada cena? Faz assim 👆"+T,
("Era para ser a mesma pessoa. Mas olha o que a inteligência artificial fez.","capa","Era a mesma pessoa","olha isso","triste"),
("Em cada cena, saiu um rosto diferente. E quem assiste percebe na hora.","rostos",0,"4 cenas, 4 pessoas"),
("Para resolver, escreve uma ficha do personagem, com detalhes que não mudam.","pedido","Mulher, 28 anos.\nCabelo castanho, liso, no ombro.\nCasaco vermelho, sempre.\nRosto redondo, olhos escuros.","Ficha do personagem"),
("Cola a ficha inteira em todos os pedidos, e usa sempre a mesma imagem de referência.","passos","Em toda cena",["Ficha inteira","Mesma referência","Mesmo estilo"]),
("Aí sim. Muda a cena, e o rosto continua igual.","rostos",1,"Agora sim"),
("Isso já aconteceu com você? Comenta aqui.","pergunta","Já aconteceu com você?",["Já","Ainda não"]))
v("2027-01-01",18,"verde","Antes de pagar qualquer ferramenta, faça este teste. Qual você já paga hoje?"+T,
("Não paga nenhuma ferramenta de inteligência artificial antes de fazer isto.","capa","Não paga ainda","faz isto antes"),
("Usa só a versão grátis por uma semana, com uma rede só.","passos","1 semana de teste",["Só o grátis","Uma rede só","Anota onde travou"]),
("Onde travou, é ali que vale gastar. Só ali.","frase","Pague só o que travou","Um item por vez"),
("Mas cuidado: se o vídeo vai vender alguma coisa, lê a licença. Muita versão grátis não permite.","lista","Leia a licença",["Uso só pessoal","Com marca d'água","Voz sem licença"],0),
("Você já paga alguma ferramenta? Qual?","pergunta","Você já paga alguma?",["Sim","Não"]))
v("2027-01-02",10,"azul","Pediu voz em português e veio com outro sotaque? O segredo é este 👆"+T,
("Você pede voz em português, e ela sai com sotaque de Portugal.","capa","Sotaque errado?","tem jeito","triste"),
("Isso acontece quando a ferramenta só diz português, sem dizer de onde.","antes","Português","Português do Brasil","Genérico","Certo"),
("Procura a opção do Brasil na lista de idiomas, e testa uma frase curta.","passos","Antes de gerar tudo",["Escolha Brasil","Teste uma frase","Ouça com fone"]),
("E escreve do jeito que se fala. Número por extenso, sem abreviação.","antes","Às 14h30","Às duas e meia da tarde","Escrito","Falado"),
("Você prefere voz de mulher ou de homem nos vídeos?","pergunta","Qual voz você prefere?",["Mulher","Homem"]))
v("2027-01-02",14,"coral","A IA erra com muita confiança. Salva este pedido de checagem 👆"+T,
("A inteligência artificial mente com muita confiança.","capa","Ela mente","com muita confiança","triste"),
("Ela pode inventar data, número, e até nome de estudo. E escreve como se fosse certeza.","lista","O que ela inventa",["Datas","Números","Estudos"],0),
("Então, antes de gravar, manda este pedido.","pedido","Liste cada fato deste roteiro.\nPara cada um, diga a fonte.\nMarque o que você não conseguiu confirmar."),
("O que ela não confirmar, você corta. E o que confirmar, você abre e confere.","passos","Depois disso",["Corte o que não confirmou","Abra as fontes"]),
("Ela já te passou alguma informação errada? Conta aqui.","pergunta","Ela já errou com você?",["Já","Nunca vi"]))
v("2027-01-02",18,"roxo","Salva e usa no seu próximo roteiro 👆"+BIO+T,
("Salva este pedido. Ele tira a cara de robô do seu texto.","capa","Tira a cara de robô","salva este pedido"),
("Olha a diferença. Antes, uma frase difícil. Depois, do jeito que a gente fala.","antes","A utilização de tomates frescos é fundamental","Tomate velho estraga o molho"),
("O pedido começa dando um papel para ela.","pedido","Seja um editor exigente.\nAponte 3 problemas do meu roteiro."),
("Depois, pede para cortar, simplificar, e encurtar as frases.","pedido","Seja um editor exigente.\nAponte 3 problemas do meu roteiro.\nCorte o que não faz falta.\nTroque palavra difícil por simples.\nNenhuma frase com mais de 15 palavras."),
("Testa no seu próximo roteiro, e me conta se melhorou.","pergunta","Testa e me conta"))
v("2027-01-03",10,"verde","Quantos vídeos você consegue manter por semana, de verdade?"+T,
("Postar sete vídeos num dia só é pior do que postar um por dia.","capa","7 num dia só","é pior que 1 por dia"),
("Quem faz tudo de uma vez cansa, e depois some por duas semanas.","antes","Sete no domingo, e depois silêncio","Um por dia, toda semana","Cansa","Dura"),
("Começa com um por dia. Deu certo por uma semana? Aí você sobe para dois.","passos","Suba aos poucos",["Semana 1: um por dia","Semana 2: dois por dia","Semana 3: três por dia"]),
("E deixa alguns prontos, guardados, para o dia em que tudo der errado.","frase","Tenha 2 de reserva","Para o dia ruim"),
("Quantos por semana você consegue manter, de verdade?","pergunta","Quantos por semana?",["1 a 3","4 a 7","Mais"]))
v("2027-01-03",14,"roxo","Menos movimento, mais realismo. Já testou assim?"+T,
("Se você pede movimento demais, o rosto derrete.","capa","O rosto derrete","por causa disto","triste"),
("Ela corre, pula, dança e olha para trás. A ferramenta não dá conta.","lista","Pedir demais",["Corre","Pula e dança","Olha para trás"],0),
("Pede um movimento só, e bem pequeno.","pedido","Anime esta imagem.\nMovimento: [ela levanta os olhos, devagar].\nCâmera: [aproxima devagar].\nO rosto e a roupa não mudam."),
("Ou nem anima. Só aproxima a câmera no editor. É grátis, e nunca deforma.","frase","Só aproxime a câmera","Grátis, em qualquer editor"),
("Já saiu alguma cena estranha para você? Conta aqui.","pergunta","Já saiu cena estranha?",["Muitas","Ainda não"]))
v("2027-01-03",18,"azul","Um juiz para reprovar seu vídeo antes do público. Salva 👆"+BIO+T,
("Salva este pedido. Ele reprova seu vídeo antes do público reprovar.","capa","Seja reprovado antes","salva este pedido"),
("Você pede para ela ser um juiz, e proíbe elogio.","pedido","Você é um juiz exigente. Não elogie."),
("Ela dá nota para o começo, para a clareza, e para os erros.","pedido","Você é um juiz exigente. Não elogie.\nDê nota de 0 a 10 para:\n- os 3 primeiros segundos\n- a clareza\n- os erros de português e de fato"),
("Menos de oito em qualquer item, está reprovado. E ela explica o motivo.","pedido","Você é um juiz exigente. Não elogie.\nDê nota de 0 a 10 para:\n- os 3 primeiros segundos\n- a clareza\n- os erros de português e de fato\nMenos de 8 em qualquer item: reprovado. Diga o motivo."),
("Testa com o seu último roteiro. Que nota ele tirou?","pergunta","Que nota ele tirou?"))
v("2027-01-04",10,"coral","Segurança primeiro. Você já ligou a verificação em duas etapas?"+T,
("Nunca escreve sua senha numa conversa com a inteligência artificial.","capa","Nunca passe a senha","nem para a IA","triste"),
("Quando for ligar uma rede, quem pede a senha é o site oficial da própria rede.","antes","Me manda sua senha aqui","Entrar pelo site oficial da rede","Golpe","Certo"),
("Antes de autorizar, confere o endereço, e lê o que está sendo liberado.","passos","Antes de permitir",["Confira o endereço","Leia as permissões","Saiba como cancelar"]),
("E liga a verificação em duas etapas em todas as contas.","redes","Duas etapas em tudo",["Instagram","TikTok","YouTube"]),
("Você já ligou a sua? Responde aqui.","pergunta","Já ligou a sua?",["Já","Vou ligar"]))
v("2027-01-04",14,"roxo","Curtida engana. Olha estes três números no seu último vídeo."+BIO+T,
("Curtida é o número que mais engana criador de vídeo.","capa","Curtida engana","olhe estes 3"),
("O primeiro é quanto do vídeo a pessoa assistiu.","curva",1,"1. Quem ficou"),
("O segundo é quem salvou, ou mandou para alguém. É sinal de que o vídeo foi útil.","frase","2. Quem salvou ou enviou","Sinal de vídeo útil"),
("O terceiro é quem seguiu depois de assistir.","frase","3. Quem seguiu depois","Seu tema combina com o canal"),
("Qual desses você olha hoje? Um, dois ou três?","pergunta","Qual você olha?",["1","2","3"]))
v("2027-01-04",18,"azul","Seus comentários são uma lista de ideias. Qual pergunta você mais recebe?"+T,
("Seu próximo vídeo já está escrito. Está nos comentários.","capa","Já está escrito","nos comentários"),
("Alguém perguntou? Então mais gente tem a mesma dúvida.","coment","Marina","Dá para fazer sem forno?","Dá, sim! Na frigideira, com tampa. Vou mostrar num vídeo."),
("Este pedido junta as perguntas, e transforma em ideia de vídeo.","pedido","Leia os comentários abaixo.\nJunte as perguntas parecidas.\nPara cada grupo, sugira um vídeo com o gancho pronto.\n[cole os comentários aqui]"),
("Responde a pessoa, e avisa quando o vídeo sair. Ela volta para ver.","passos","E não esqueça",["Responda na hora","Faça o vídeo","Avise a pessoa"]),
("Que pergunta você mais recebe? Escreve aqui.","pergunta","O que mais te perguntam?"))
v("2027-01-05",10,"roxo","Faz este teste com seu último vídeo: tira o som. Passou ou reprovou?"+T,
("Faz um teste. Assiste seu último vídeo sem som.","capa","Tira o som","e assiste de novo"),
("Dá para entender a ideia? Se não dá, você perde quem está no ônibus, no trabalho, na fila.","lista","Quem vê sem som",["No ônibus","No trabalho","Na fila"],1),
("Cada cena precisa mostrar o que a voz está dizendo. Falou de café, mostra café.","antes","A voz fala de café, a tela mostra uma praia","A voz fala de café, a tela mostra café","Confuso","Claro"),
("E a legenda completa o resto. Curta, grande, e no tempo da fala.","celular","Curta e grande","No tempo da fala",.6),
("E aí, seu vídeo passou no teste?","pergunta","Passou no teste?",["Passou","Reprovou"]))
v("2027-01-05",14,"verde","Uma mudança por semana. Qual vai ser a sua?"+BIO+T,
("Se você muda tudo de uma vez, nunca vai saber o que funcionou.","capa","Não mude tudo","de uma vez"),
("Novo horário, nova voz, novo tema. O vídeo foi bem. Mas por quê?","lista","Mudou tudo junto",["Horário","Voz","Tema"],0),
("Muda uma coisa só por semana, e deixa o resto igual.","passos","Uma por semana",["Semana 1: o começo","Semana 2: o horário","Semana 3: a duração"]),
("Funcionou? Fica. Não funcionou? Volta como era.","frase","Funcionou? Fica","Não funcionou? Volta"),
("Qual vai ser a sua mudança desta semana?","pergunta","O que você vai mudar?",["Começo","Horário","Duração"]))
v("2027-01-05",18,"coral","Quatro informações mudam tudo no seu pedido. Salva 👆"+T,
("Seu pedido para a inteligência artificial precisa de quatro coisas.","capa","4 coisas","no seu pedido"),
("Sem isso, ela chuta. E o vídeo sai igual ao de todo mundo.","antes","Faz um vídeo legal","Receita de 3 ingredientes, para quem mora sozinho"),
("Diz o tema, o público, a quantidade, e o horário.","lista","As 4 coisas",["Tema","Público","Quantidade","Horário"],1),
("Fica assim. É só trocar o que está marcado.","pedido","Tema: [receitas rápidas]\nPúblico: [quem mora sozinho]\nQuantidade: [3] vídeos por dia\nHorários: [10h, 14h e 18h], Brasília"),
("Qual dessas quatro você sempre esquece?","pergunta","Qual você esquece?",["Tema","Público","Horário"]))
v("2027-01-06",10,"azul","Imagem bonita, palavra errada. Peça a cena lisa e escreva você no editor 👆"+T,
("A inteligência artificial desenha bem, mas ainda escreve torto.","capa","Desenha bem","mas escreve torto","triste"),
("Na placa ou na embalagem, pode sair letra trocada, acento errado, e até palavra que não existe.","lista","O que sai errado",["Letra trocada","Acento errado","Palavra inventada"],0),
("Então, pede a cena lisa, sem nenhum texto.","pedido","Crie a imagem de [uma padaria de bairro, de manhã].\nPlacas e embalagens lisas.\nNenhuma letra, nenhum número."),
("Depois, escreve por cima, no editor. Sai certo, e você muda quando quiser.","passos","O texto é com você",["Gere a cena lisa","Abra no editor","Escreva por cima"]),
("E olha bem o fundo da imagem. Às vezes sobra uma letra perdida lá atrás.","frase","Olhe bem o fundo","Pode sobrar letra perdida"),
("Qual foi a palavra mais estranha que já saiu para você?","pergunta","Qual a palavra mais estranha?"))
v("2027-01-06",14,"coral","Avise o formato antes de criar a imagem. Você pede em pé ou deitada?"+T,
("Mais da metade da sua imagem pode sumir no vídeo de celular.","capa","Metade sumiu","na tela do celular","triste"),
("Se a imagem nasce deitada, os lados são cortados para caber na tela em pé.","antes","O celular corta os dois lados","Aparece inteira na tela","Deitada","Em pé"),
("Então avisa no pedido: imagem em pé, nove por dezesseis.","pedido","Crie a imagem em pé, formato 9:16.\nCena: [uma cozinheira cortando tomate]."),
("E pede o principal no centro, sem nada importante nas pontas.","pedido","Crie a imagem em pé, formato 9:16.\nCena: [uma cozinheira cortando tomate].\nO principal fica no centro.\nNada importante no topo, embaixo ou nos lados."),
("Já tem uma deitada? Deixa ela inteira no meio, e põe uma cópia desfocada no fundo.","passos","Já tem uma deitada?",["Deixe inteira no meio","Ponha uma cópia atrás","Desfoque a cópia"]),
("Você costuma pedir em pé, deitada, ou nem repara?","pergunta","Como você pede?",["Em pé","Deitada","Nem reparo"]))
v("2027-01-06",18,"roxo","Um assunto, cinco vídeos diferentes. Salva e troca o tema 👆"+BIO+T,
("Salva este pedido. Ele transforma um assunto em cinco vídeos.","capa","1 assunto, 5 vídeos","salva este pedido"),
("Primeiro, escolhe um assunto bem pequeno. Quanto menor, mais claro fica o vídeo.","antes","Café","Café coado em casa","Grande demais","Bom tamanho"),
("Depois, pede cinco jeitos de olhar para ele: erro, passo a passo, comparação, mito e dúvida.","pedido","Meu assunto: [café coado em casa].\nCrie 5 ideias de vídeo:\n1. um erro comum\n2. um passo a passo\n3. uma comparação\n4. um mito\n5. uma dúvida"),
("E pede uma dica diferente em cada um, já com a primeira frase pronta.","pedido","Meu assunto: [café coado em casa].\nCrie 5 ideias de vídeo:\n1. um erro comum\n2. um passo a passo\n3. uma comparação\n4. um mito\n5. uma dúvida\nUse uma dica diferente em cada uma. Escreva a primeira frase de todas."),
("Confere se as dicas são verdadeiras, e posta uma por dia.","frase","Confira e poste","Uma ideia por dia"),
("Qual assunto você vai testar primeiro? Escreve aqui.","pergunta","Qual vai ser o seu assunto?"))
