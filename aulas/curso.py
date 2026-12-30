"""Conteúdo do curso: cada fala = (texto narrado, modelo de cena, dados da cena)."""
A={}
def aula(id,titulo,tarefa,*f): A[id]={"titulo":titulo,"tarefa":tarefa,"falas":[{"t":x[0],"c":list(x[1:])} for x in f]}

aula("1.2","Grátis ou paga: qual escolher","Abra a aba Ferramentas do aplicativo e marque uma opção para cada função: comando, imagem, voz, montagem e conexão.",
("Nesta aula, você vai decidir onde vale a pena gastar, e onde não vale.","titulo","Grátis ou paga:","qual escolher","Módulo 1, aula 2"),
("Primeiro, faça uma pergunta: este vídeo vai vender alguma coisa, ou ganhar dinheiro?","destaque","Vai ganhar dinheiro?","Essa resposta muda tudo"),
("Se vai, olhe a licença. Muita ferramenta grátis só deixa usar o vídeo para fins pessoais.","alerta","Leia a licença","Grátis para testar não é grátis para vender"),
("Quem comanda tudo é a inteligência artificial de conversa. No plano grátis, ela tem limite de uso. No pago, ela trabalha sozinha no horário marcado.","ferr","IA que comanda","Claude, por exemplo","Conversa, com limite de uso","Mais uso e tarefas agendadas"),
("Para a voz, existe opção aberta e gratuita, que pode ser usada até em trabalho comercial. Confira sempre a licença da voz.","ferr","Narração","Kokoro, Piper ou ElevenLabs","Modelos abertos, que rodam sem pagar","Vozes mais naturais, com licença"),
("Para gerar cenas realistas, o grátis costuma ter marca d'água. Animação dois dê, como esta aula, não precisa disso.","ferr","Imagem e vídeo","Kling, por exemplo","Poucos testes, com marca d'água","Sem marca e com uso comercial"),
("Para ligar as redes, o plano grátis geralmente aceita uma conta só. Para usar três redes, conte com um plano pago.","ferr","Conexão com as redes","Windsor, por exemplo","Uma conta, depois do período de teste","Várias redes ao mesmo tempo"),
("Então, comece assim: tudo no grátis, por uma semana, com uma rede só.","passos","A ordem que economiza",["Uma semana no grátis","Uma rede só","Anote onde travou","Pague só esse item"]),
("Anote onde travou. É esse item, e só ele, que você paga primeiro.","destaque","Pague o que travou","Um item de cada vez","verde"),
("E confira o preço no site oficial, na hora de assinar. Eles mudam bastante.","alerta","Preço muda","Veja sempre no site oficial"),
("Sua tarefa: abra a aba Ferramentas aqui do aplicativo, e escolha uma opção para cada função.","tarefa",["Escolher a IA que comanda","Escolher a voz","Escolher como fazer as cenas","Escolher a conexão"]),
("Na próxima aula, a gente cria as contas do jeito certo.","prox","Criar as contas","do jeito certo"))

aula("1.3","Criar as contas do jeito certo","Crie o e-mail do canal, faça as contas com senhas diferentes e ligue a verificação em duas etapas.",
("Criar conta parece simples, mas um erro aqui pode derrubar o seu canal depois.","titulo","Criar as contas","do jeito certo","Módulo 1, aula 3"),
("Comece com um e-mail só para o canal. Assim, tudo fica no mesmo lugar, separado da sua vida pessoal.","passos","A base do canal",["Um e-mail só do canal","Uma senha para cada site","Verificação em duas etapas"]),
("Use uma senha diferente em cada site, e guarde num gerenciador de senhas.","lista","Senhas seguras",["Uma senha diferente por site","Guardadas num gerenciador","Nunca em print ou conversa"]),
("Ligue a verificação em duas etapas. É ela que segura a conta se alguém descobrir a senha.","destaque","Duas etapas","Senha mais um código no seu celular","verde"),
("Agora, uma regra de ouro. Nunca escreva sua senha numa conversa com a inteligência artificial.","alerta","Nunca passe sua senha","Nem para a IA, nem para quem diz ser suporte"),
("Quando for conectar uma conta, a própria rede abre uma tela de permissão. É ali, no site oficial, que você entra.","tela","Permitir acesso?",["Ver seu perfil","Publicar vídeos","Ler comentários","Permitir"],3),
("Leia o que está sendo liberado. Se aparecer algo que não faz sentido, cancele.","lista","Antes de permitir, veja",["O endereço é o site oficial?","O que está sendo liberado?","Eu sei como cancelar depois?"]),
("Escolha o mesmo nome de usuário nas três redes. Fica fácil de achar, e parece profissional.","redes","@seucanal"),
("E cuidado com aplicativos que prometem seguidores. Eles podem roubar ou bloquear a sua conta.","evite","Fuja disso",["Comprar seguidores","Aplicativo pirata","Emprestar a conta"]),
("Sua tarefa: crie o e-mail do canal, faça as contas, e ligue as duas etapas em todas.","tarefa",["Criar o e-mail do canal","Criar as contas","Ligar as duas etapas"]),
("No próximo módulo, a gente prepara cada rede para receber postagem automática.","prox","Preparar cada conta","para receber postagem"))

aula("2.1","Preparar cada conta para receber postagem","Mude seu Instagram para conta profissional e complete o perfil das três redes.",
("Antes de ligar a automação, cada rede precisa estar preparada. Vamos uma por uma.","titulo","Preparar cada conta","","Módulo 2, aula 1"),
("No Instagram, a conta precisa ser profissional. Pode ser de criador ou de empresa. Conta pessoal não aceita postagem automática.","lado","Pessoal",["Não aceita automação","Não mostra números"],"Profissional",["Aceita automação","Mostra os números"]),
("A mudança é grátis, e fica nas configurações do próprio Instagram, na parte do tipo de conta.","tela","Configurações",["Sua conta","Privacidade","Tipo de conta","Ajuda"],2),
("No YouTube, você precisa ter um canal criado. Vídeo vertical e curto entra como Shorts.","fone","Vertical e curto","Shorts"),
("No TikTok, a conta precisa estar ativa e com o e-mail ou o telefone confirmado.","lista","No TikTok",["Conta ativa","E-mail ou telefone confirmado","Perfil público"]),
("Agora, o perfil. Em três segundos, a pessoa tem que entender sobre o que é o canal.","destaque","3 segundos","É o tempo que seu perfil tem"),
("Use uma foto simples, um nome claro, e uma frase dizendo o que ela ganha ao seguir.","lista","Perfil que convence",["Foto simples, que se lê pequena","Nome que diz o tema","Uma frase com o benefício","Um link só"]),
("Olha a diferença. Antes: amo vídeos e vida. Depois: uma receita de cinco minutos por dia.","antes","Amo vídeos e a vida","Uma receita de 5 minutos por dia"),
("Antes de automatizar, publique um vídeo na mão em cada rede. Isso mostra que a conta está funcionando.","redes","1 vídeo na mão"),
("Sua tarefa: deixe o Instagram profissional, e complete os três perfis.","tarefa",["Instagram profissional","Foto e nome iguais nas três","Frase do perfil","Um vídeo publicado na mão"]),
("Na próxima aula, a gente liga essas contas à inteligência artificial.","prox","Ligar as contas","à IA"))

aula("2.2","Ligar as contas à IA","Conecte uma rede só e pergunte à IA quais contas ela está vendo.",
("Agora vem a ponte: ligar as suas redes à inteligência artificial.","titulo","Ligar as contas","à IA","Módulo 2, aula 2"),
("Funciona assim. No meio, fica um serviço de conexão. De um lado, as suas redes. Do outro, a inteligência artificial.","passos","Como a ponte funciona",["Suas redes","Serviço de conexão","A IA que comanda"]),
("Neste curso, o exemplo é o Uíndisor. Você cria a conta nele e conecta as redes por lá.","ferr","Windsor","Liga suas redes à IA","Período de teste e depois uma conta","Várias redes ao mesmo tempo"),
("Primeiro passo: dentro dele, escolha a rede que você quer conectar.","tela","Conectar rede",["Instagram","TikTok","YouTube","Facebook"],0),
("Segundo passo: a rede abre a tela dela, pedindo permissão. Entre na sua conta e autorize.","tela","Permitir acesso?",["Ver seu perfil","Publicar vídeos","Ler comentários","Permitir"],3),
("Terceiro passo: na inteligência artificial, abra a parte de conectores, procure o serviço, e conecte.","tela","Conectores",["Agenda","E-mail","Windsor","Arquivos"],2),
("Pronto. Agora, teste a ligação com uma pergunta simples.","pedido","Quais contas de rede social você consegue ver? Me diga o nome de cada uma e o que você consegue fazer nela."),
("Se ela responder com o nome certo do seu perfil, a ponte está de pé.","resposta","Vejo uma conta do Instagram: @seucanal. Consigo publicar vídeos, ler comentários e responder."),
("Se não aparecer nada, quase sempre é permissão faltando. Desconecte, conecte de novo, e aceite tudo o que o seu uso precisa.","lista","Não apareceu?",["Conferir se a conta é profissional","Desconectar e conectar de novo","Conferir as permissões"]),
("Conecte uma rede por vez. Se der erro, você sabe exatamente onde foi.","destaque","Uma rede por vez","Fica fácil achar o erro","verde"),
("Sua tarefa: conecte a primeira rede, e faça a pergunta de teste.","tarefa",["Criar a conta no serviço","Conectar uma rede","Conectar à IA","Fazer a pergunta de teste"]),
("Na próxima aula, a gente faz a primeira postagem de teste.","prox","A primeira","postagem de teste"))

aula("2.3","Fazer a primeira postagem de teste","Peça para a IA publicar um vídeo de teste e confira no aplicativo da rede.",
("Chegou a hora de ver funcionar. Vamos publicar o primeiro vídeo pela inteligência artificial.","titulo","A primeira","postagem de teste","Módulo 2, aula 3"),
("Escolha um vídeo que você já tem, simples e sem risco. É só um teste.","fone","Vídeo de teste","Teste"),
("Confira o formato. Vídeo em pé, em eme pê quatro, com mais de três segundos.","confere","Formato do vídeo",["Em pé, nove por dezesseis","Arquivo MP4","Mais de 3 segundos","Som funcionando"]),
("Agora, o pedido. Repare que ele manda mostrar tudo antes de publicar.","pedido","Quero publicar este vídeo no [Instagram].\nEscreva uma legenda curta, com até 3 hashtags.\nMe mostre a legenda e o nome da conta antes.\nSó publique depois que eu responder: pode postar."),
("Ela mostra a legenda e a conta. Você lê com calma.","resposta","Vou publicar em @seucanal, com a legenda: Teste do nosso novo formato. Posso postar?"),
("Está certo? Então responda: pode postar.","coment","Você","Pode postar.","Publicado! Aqui está o link do vídeo."),
("Agora abra o aplicativo da rede, e confira com os próprios olhos.","confere","Confira na rede",["O vídeo aparece no perfil","O som está ligado","A legenda está inteira","A capa ficou boa"]),
("Se algo saiu errado, apague, corrija e tente de novo. Teste existe para isso.","destaque","Errou? Tudo bem","Apague, corrija e repita","sol"),
("Não faça dez testes seguidos no mesmo dia. As redes têm limite de postagem, e podem desconfiar.","alerta","Sem exagero","Poucos testes por dia"),
("Sua tarefa: publique o primeiro vídeo de teste, e confira na rede.","tarefa",["Escolher o vídeo","Mandar o pedido","Ler antes de aprovar","Conferir na rede"]),
("No próximo módulo, a gente monta o pedido completo, que comanda tudo.","prox","O pedido:","tema e estilo"))

aula("3.1","Dizer o tema e o estilo dos vídeos","Escreva em uma frase o tema, o público e o estilo do seu canal.",
("A inteligência artificial faz o que você pede. Se o pedido é vago, o vídeo sai vago.","titulo","Tema e estilo","dos seus vídeos","Módulo 3, aula 1"),
("Olha a diferença entre pedir um vídeo legal, e pedir um vídeo para alguém.","antes","Faça um vídeo legal de comida","Receita de 3 ingredientes, para quem chega cansado do trabalho"),
("Um bom tema tem três partes: o assunto, para quem é, e o que a pessoa ganha.","passos","A fórmula do tema",["Assunto","Para quem","O que ela ganha"]),
("Exemplo: receitas rápidas, para quem mora sozinho, gastando pouco.","partes",["Receitas rápidas","Quem mora sozinho","Gastar pouco"],""),
("Escolha um tema que aguente trinta vídeos. Se você não consegue listar dez ideias agora, ele é estreito demais.","destaque","10 ideias agora?","Se não saem, mude o tema","sol"),
("Agora, o estilo. É como o vídeo fala e como ele aparece.","lista","Estilo é escolher",["O tom: calmo, divertido ou sério","O visual: desenho, foto ou animação","A voz: feminina ou masculina","As cores, sempre as mesmas"]),
("Use sempre as mesmas cores e a mesma voz. É assim que a pessoa reconhece você no meio de tantos vídeos.","fone","Sempre igual","Sua marca"),
("Diga também o que você não quer. Isso evita muito retrabalho.","evite","Diga o que não quer",["Gírias demais","Música alta","Promessa exagerada"]),
("Juntando tudo, o começo do seu pedido fica assim.","pedido","Tema: [receitas de 3 ingredientes]\nPúblico: [quem mora sozinho e gasta pouco]\nTom: [divertido e direto]\nVisual: [animação 2D, azul e amarelo]\nEvite: [gírias e promessas exageradas]"),
("Sua tarefa: preencha essas cinco linhas com o seu canal.","tarefa",["Tema","Público","Tom e visual","O que evitar"]),
("Na próxima aula: quantos vídeos por dia, e em quais horários.","prox","Quantos por dia","e em quais horários"))

aula("3.2","Dizer quantos por dia e em quais horários","Defina sua quantidade, seus horários e escreva essas linhas no pedido.",
("Quantos vídeos por dia? Um? Três? Dez? Vamos escolher sem se enganar.","titulo","Quantos por dia","e quais horários","Módulo 3, aula 2"),
("Mais importante que a quantidade é não parar. Um por dia, todo dia, vence sete num dia só.","lado","7 num dia só",["Cansa quem segue","Depois some"],"1 por dia",["Cria costume","Dá para manter"]),
("Comece com um por dia. Quando a primeira semana sair sem erro, suba para dois, e depois para três.","passos","Suba aos poucos",["Semana 1: um por dia","Semana 2: dois por dia","Semana 3: três por dia"]),
("Sobre horário, não existe hora mágica. Existe a hora em que o seu público pega no celular.","destaque","Não há hora mágica","Há a hora do seu público"),
("Um bom ponto de partida é espalhar os vídeos. Às dez da manhã, às duas da tarde, e às seis da tarde.","relogio",[10,14,18]),
("Mantenha esses horários por duas semanas. Mudar todo dia não deixa você aprender nada.","calend","2 semanas iguais",3),
("Depois, compare os números. E mude somente o horário mais fraco.","lista","Depois de 2 semanas",["Compare os três horários","Troque só o mais fraco","Espere mais 2 semanas"]),
("No pedido, escreva o horário e o fuso. Senão, a inteligência artificial pode postar na hora errada.","alerta","Diga o fuso","Escreva: horário de Brasília"),
("Fica assim.","pedido","Quantidade: [3] vídeos por dia\nHorários: [10h, 14h e 18h], horário de Brasília\nRedes: [Instagram, TikTok e YouTube]\nDias: [todos os dias]"),
("Sua tarefa: escolha a sua quantidade e os seus horários, e escreva essas linhas.","tarefa",["Quantidade que dá para manter","Horários fixos","Fuso escrito no pedido"]),
("Na próxima aula, as regras que protegem o seu canal.","prox","As regras que","a IA precisa seguir"))

aula("3.3","As regras que a IA precisa seguir","Junte tema, quantidade e regras em um pedido só e salve no seu celular.",
("Um bom pedido também diz o que não pode. São as regras que protegem o seu canal.","titulo","As regras que","a IA precisa seguir","Módulo 3, aula 3"),
("Regra um: nada de usar o que é dos outros. Música famosa, personagem conhecido, marca. Isso pode derrubar o vídeo.","evite","Não é seu, não use",["Música famosa","Personagem conhecido","Marca de empresa","Vídeo de outra pessoa"]),
("Regra dois: não inventar. A inteligência artificial escreve com muita certeza, até quando está errada.","alerta","Ela pode inventar","Peça a fonte e confira"),
("Regra três: avisar que foi feito com inteligência artificial, quando a rede pedir. As três têm um botão para isso.","redes","Feito com IA"),
("Isso vale principalmente para cena realista, que parece gravada de verdade.","lado","Precisa avisar",["Pessoa que parece real","Cena que parece real"],"Costuma ser livre",["Desenho animado","Ajuste de cor ou som"],1),
("Regra quatro: nada de depoimento inventado, nem de promessa de ganho.","evite","Não prometa",["Depoimento inventado","Dinheiro garantido","Cura ou milagre"]),
("Regra cinco: na primeira semana, você aprova cada vídeo antes de sair.","destaque","Você aprova","Na primeira semana, todos","verde"),
("Agora, junte tudo num pedido só. Ele está pronto na aba Prompts, é só copiar.","pedido","Regras:\n- Não use marcas, músicas ou personagens de outros.\n- Não invente fatos nem depoimentos.\n- Avise que é IA quando a rede pedir.\n- Na primeira semana, me mostre antes de postar."),
("E termine com esta frase, que vale ouro.","pedido","Antes de começar, me diga o que falta para você conseguir fazer isso."),
("Ela vai listar o que falta. Aí você resolve antes, e não no meio do caminho.","resposta","Faltam duas coisas: a conta do TikTok não está conectada, e você ainda não escolheu a voz."),
("Sua tarefa: monte o seu pedido completo, e guarde num lugar fácil.","tarefa",["Copiar o pedido principal","Trocar o que está entre colchetes","Salvar no celular"]),
("No próximo módulo, os prompts de roteiro. Começando pelo gancho.","prox","O gancho dos","3 primeiros segundos"))

aula("4.1","O gancho dos 3 primeiros segundos","Gere dez ganchos para o seu tema e escolha um.",
("A maioria das pessoas decide em poucos segundos se fica ou se passa. Essa decisão se chama gancho.","titulo","O gancho dos","3 primeiros segundos","Módulo 4, aula 1"),
("Quando o começo é fraco, a linha despenca. Quase ninguém chega no fim.","curva",0),
("Quando o começo prende, muita gente fica. E a rede mostra o vídeo para mais pessoas.","curva",1),
("O que mata o começo? Se apresentar, dar bom dia, e explicar o que vai falar.","evite","Começos que matam",["Oi, gente, tudo bem?","Hoje eu vou falar sobre...","Antes de começar, me segue"]),
("O que funciona é abrir uma pergunta na cabeça de quem assiste.","lista","Ganchos que funcionam",["Erro: você estraga o café assim","Pergunta: por que o pão murcha?","Surpresa: isso tem 3 corações","Cena: já começa no problema"]),
("Veja a mudança. Antes: dicas de café. Depois: você estraga o café antes de ligar o fogão.","antes","Dicas de café","Você estraga o café antes de ligar o fogão"),
("Mas atenção: o vídeo tem que entregar o que o gancho prometeu. Senão, a pessoa se sente enganada, e não volta.","alerta","Prometeu, cumpra","Gancho falso queima o canal"),
("Este é o prompt. Peça dez, porque os primeiros costumam ser os mais óbvios.","pedido","Escreva 10 ganchos para um vídeo curto sobre [tema].\nMáximo de 12 palavras cada.\nCada um deve abrir uma pergunta na cabeça.\nPrometa só o que o vídeo entrega.\nEscolha os 3 melhores e explique em uma frase."),
("Leia em voz alta os três finalistas. O melhor é o que você falaria para um amigo.","destaque","Leia em voz alta","Parece conversa? É esse","verde"),
("Sua tarefa: gere os dez, e escolha um.","tarefa",["Rodar o prompt","Ler os 3 em voz alta","Escolher 1"]),
("Na próxima aula, esse gancho vira uma história em três partes.","prox","A história","em três partes"))

aula("4.2","A história em três partes","Gere o roteiro das três partes da sua história.",
("Se um vídeo prende, três prendem mais. Vamos transformar uma ideia numa pequena série.","titulo","A história","em três partes","Módulo 4, aula 2"),
("A parte um apresenta e deixa um mistério. A dois piora o problema. A três resolve.","partes",["Um mistério","O problema piora","A resposta"]),
("Um exemplo. Parte um: ela acha um bilhete com o nome dela, na poltrona do ônibus.","fone","O bilhete","Parte 1"),
("Parte dois: o bilhete tem a data de amanhã. E a letra é dela.","fone","Data de amanhã","Parte 2"),
("Parte três: ela entende quem escreveu, e por quê. E a história fecha.","fone","A resposta","Parte 3"),
("Cada parte precisa funcionar sozinha. Quem cair direto na dois tem que entender.","lista","Cada parte tem",["Uma frase que situa","Um acontecimento","Um final que puxa a próxima"]),
("E a história precisa terminar mesmo. Enrolar para sempre cansa, e a pessoa para de seguir.","alerta","Termine a história","Prometeu 3 partes, entregue 3"),
("Funciona também para dica. Parte um, o erro. Parte dois, o motivo. Parte três, a solução.","partes",["O erro","O motivo","A solução"]),
("O prompt é este.","pedido","Crie uma história de [estilo] em 3 partes, de até 45 segundos cada.\nParte 1: apresente e termine com um mistério.\nParte 2: piore o problema e faça uma virada.\nParte 3: resolva e feche a história.\nFrases curtas, fáceis de falar em voz alta."),
("Poste as três no mesmo dia, e avise no final de cada uma o horário da próxima.","relogio",[10,14,18]),
("Sua tarefa: gere as três partes da sua primeira história.","tarefa",["Rodar o prompt","Conferir os três finais","Guardar os roteiros"]),
("Na próxima aula, a gente faz a inteligência artificial revisar o próprio texto.","prox","Mandar a IA revisar","o próprio texto"))

aula("4.3","Mandar a IA revisar o próprio texto","Passe o prompt de revisão no seu roteiro e leia em voz alta.",
("O primeiro texto quase nunca é o melhor. Mas você não precisa reescrever: mande revisar.","titulo","Mandar a IA revisar","o próprio texto","Módulo 4, aula 3"),
("Texto de máquina tem cara de máquina. Frase comprida, palavra difícil, e tudo muito certinho.","lado","Cara de robô",["Frase comprida","Palavra difícil","Tudo igual"],"Cara de gente",["Frase curta","Palavra do dia a dia","Ritmo variado"]),
("Compare. Antes: a utilização de ingredientes frescos é fundamental. Depois: tomate velho estraga o molho.","antes","A utilização de ingredientes frescos é fundamental","Tomate velho estraga o molho"),
("Por isso, peça uma revisão com papel definido: agora você é um editor exigente.","resposta","Achei 3 problemas: a frase 2 está longa, a 4 repete a 1, e o final não puxa a próxima parte."),
("Este é o prompt de revisão.","pedido","Agora seja um editor exigente.\nLeia o roteiro e aponte 3 problemas.\nCorte o que não faz falta.\nTroque palavras difíceis por simples.\nNenhuma frase com mais de 15 palavras.\nDepois, me mostre a versão nova."),
("Se tem fato, número ou data, faça uma segunda revisão, só de verdade.","pedido","Liste cada fato deste roteiro.\nPara cada um, diga a fonte.\nMarque o que você não conseguiu confirmar."),
("O que ela não confirmar, você corta. Um erro publicado custa mais que um vídeo a menos.","alerta","Não confirmou? Corte","Melhor um vídeo a menos"),
("Por último, o teste da voz. Leia o texto inteiro em voz alta, com o relógio na mão.","confere","O teste da voz",["Cabe em 45 segundos","Não trava a língua","O fim chama para algo"]),
("Uma conta rápida: em português, cento e dez palavras dão perto de quarenta e cinco segundos.","destaque","110 palavras","Perto de 45 segundos"),
("Sua tarefa: revise o seu roteiro com os dois prompts.","tarefa",["Revisão de texto","Revisão de fatos","Leitura em voz alta"]),
("No próximo módulo, a gente cria o personagem.","prox","Criar o","personagem"))

aula("5.1","Criar o personagem","Escreva a ficha do seu personagem com pelo menos cinco detalhes fixos.",
("Personagem bom é aquele que a pessoa reconhece num segundo. Vamos criar o seu.","titulo","Criar o","personagem","Módulo 5, aula 1"),
("O segredo é uma ficha. Quanto mais detalhe fixo você escrever, menos a inteligência artificial inventa.","pers",["Mulher, 28 anos","Cabelo castanho, liso, no ombro","Casaco vermelho, sempre","Rosto redondo, olhos escuros"]),
("Escolha uma marca forte. Uma cor de roupa, um chapéu, um óculos. É ela que faz reconhecer de longe.","destaque","Uma marca forte","Casaco vermelho, óculos, chapéu","coral"),
("Evite palavra vaga. Bonita, legal, estiloso: cada vez sai uma pessoa diferente.","antes","Uma mulher bonita e estilosa","28 anos, cabelo castanho no ombro, casaco vermelho"),
("O prompt da ficha é este.","pedido","Crie a ficha de um personagem para vídeos de [tema].\nIdade, rosto, cabelo, roupa e uma marca visual fixa.\nSó detalhes que dá para desenhar.\nEscreva tudo em um parágrafo, para eu copiar em cada imagem."),
("Depois, peça a imagem de referência: fundo liso, corpo inteiro, de frente.","pedido","[Cole aqui a ficha]\nCorpo inteiro, de frente, fundo liso.\nEstilo: [animação 2D], traço simples.\nFormato em pé, 9 por 16.\nSem texto na imagem."),
("Não use o rosto de famoso, nem de conhecido, sem autorização. Crie alguém que não existe.","evite","Não use",["Rosto de famoso","Foto de conhecido","Personagem de filme"]),
("E olhe os detalhes. Mão, dente, orelha e letra são onde mais aparece erro.","confere","Confira a imagem",["Mãos com 5 dedos","Olhos alinhados","Roupa igual à ficha","Nada escrito torto"]),
("Guarde a imagem aprovada. Ela vai ser a referência de todas as outras.","fone","Imagem de referência","Guarde"),
("Sua tarefa: escreva a ficha, e aprove uma imagem de referência.","tarefa",["Ficha com 5 detalhes","Uma marca forte","Imagem aprovada"]),
("Na próxima aula, o desafio: manter o mesmo rosto em todas as cenas.","prox","O mesmo rosto","em todas as cenas"))

aula("5.2","Manter o mesmo rosto em todas as cenas","Gere três cenas com o mesmo personagem e compare lado a lado.",
("Este é o erro mais comum em vídeo com inteligência artificial: em cada cena, aparece uma pessoa diferente.","titulo","O mesmo rosto","em todas as cenas","Módulo 5, aula 2"),
("Olha só. Era para ser a mesma pessoa. Quem assiste percebe na hora, e perde a história.","rostos",0,"Três pessoas diferentes"),
("O objetivo é este: muda o lugar, muda a ação, mas a pessoa é a mesma.","rostos",1,"A mesma pessoa"),
("Para conseguir, use três coisas juntas. A ficha, a imagem de referência, e o mesmo estilo.","passos","As três travas",["Ficha igual em todo prompt","Imagem de referência","Mesmo estilo"]),
("Cole a ficha inteira em cada prompt. Não resuma, e não mude nenhuma palavra.","alerta","Não resuma a ficha","Cada palavra trocada muda o rosto"),
("O prompt de cada cena fica assim. Só a última parte muda.","pedido","[Ficha completa do personagem]\nUse a imagem anexada como referência do rosto.\nEstilo: [animação 2D], as mesmas cores.\nCena: [ela abre o bilhete, dentro do ônibus, à noite]."),
("Gere todas as cenas no mesmo dia, e na mesma ferramenta. Trocar no meio muda o resultado.","destaque","Mesma ferramenta","Do começo ao fim","roxo"),
("Se o rosto fugir, mude o enquadramento. De costas, de longe, ou só as mãos também contam a história.","lista","Truques de enquadramento",["De costas","De longe","Só as mãos","Só o objeto"]),
("No desenho dois dê feito por código, como o desta aula, o personagem é sempre idêntico. É uma saída, se você cansar de brigar com o rosto.","equipe","No 2D, ninguém muda de rosto"),
("Coloque as cenas lado a lado antes de seguir. Seu olho acha o erro na hora.","confere","Compare lado a lado",["Mesmo cabelo","Mesma roupa","Mesma idade","Mesmo traço"]),
("Sua tarefa: gere três cenas, e compare lado a lado.","tarefa",["Colar a ficha inteira","Gerar 3 cenas","Refazer a que fugiu"]),
("Na próxima aula, essas imagens ganham movimento.","prox","Dar movimento","às imagens"))

aula("5.3","Dar movimento às imagens","Anime uma cena com movimento de câmera e outra com movimento pequeno.",
("Imagem parada cansa. Mas movimento demais estraga. Vamos achar o ponto certo.","titulo","Dar movimento","às imagens","Módulo 5, aula 3"),
("O jeito mais simples é mover a câmera. Aproximar devagar cria tensão.","mov","zoom"),
("Andar de lado mostra o lugar, e dá sensação de passeio.","mov","lado"),
("Isso qualquer editor faz, de graça, e nunca deforma o rosto.","destaque","Grátis e seguro","Mover a câmera não deforma nada","verde"),
("O segundo jeito é a ferramenta que anima a imagem. Ela mexe o cabelo, a chuva, o olhar.","mov","vida"),
("Peça um movimento pequeno, e um só. Quanto mais coisa se mexe, mais o rosto se deforma.","lado","Pedir demais",["Ela corre, pula e dança","O rosto derrete"],"Pedir pouco",["Ela vira o rosto devagar","Parece real"]),
("O prompt é curto.","pedido","Anime esta imagem.\nMovimento: [ela levanta os olhos, devagar].\nCâmera: [aproxima bem devagar].\nO rosto e a roupa não mudam.\nDuração: [5] segundos."),
("Troque de cena a cada três ou quatro segundos. Num vídeo de quarenta segundos, são umas dez cenas.","destaque","10 a 12 cenas","Para um vídeo de 40 segundos"),
("E cada cena precisa mostrar o que a voz está dizendo. Se a voz fala do bilhete, mostre o bilhete.","fone","Mostre o que fala","Voz = cena"),
("Assista sem som. Se der para entender a ideia, as cenas estão boas.","confere","Assista sem som",["Dá para entender?","Nada deforma?","Nenhuma cena longa demais?"]),
("Sua tarefa: anime duas cenas, uma de cada jeito.","tarefa",["Uma com câmera","Uma com movimento pequeno","Assistir sem som"]),
("No próximo módulo, a voz.","prox","Gerar a","narração"))

aula("6.1","Gerar a narração","Gere a narração da parte 1 e ouça com fone de ouvido.",
("A voz carrega o vídeo. Imagem simples com voz boa funciona. O contrário, não.","titulo","Gerar a","narração","Módulo 6, aula 1"),
("Primeiro, escolha uma voz brasileira. Se a ferramenta só diz português, pode sair com sotaque de Portugal.","alerta","Peça voz do Brasil","Só português pode vir de Portugal"),
("Procure a opção pê tê bê érre, ou português do Brasil, e teste uma frase curta antes.","tela","Idioma da voz",["Português","Português (Brasil)","Espanhol","Inglês"],1),
("Escolha uma voz só, e fique com ela. A voz é parte da sua marca.","onda","Uma voz só, em todos os vídeos"),
("Depois, prepare o texto para ser falado. Escreva os números por extenso.","antes","Às 14h30, por R$ 19,90","Às duas e meia, por dezenove e noventa","Escrito","Falado"),
("Palavra estrangeira costuma sair errada. Escreva do jeito que se fala.","antes","Windsor","Uíndisor","Escrito","Falado"),
("Use a pontuação como freio. Vírgula é uma pausa curta. Ponto é uma pausa maior.","lista","Pontuação é ritmo",["Vírgula: pausa curta","Ponto: pausa maior","Pergunta: a voz sobe"]),
("Gere uma frase por vez, e não o texto inteiro. Se uma sair ruim, você refaz só ela.","destaque","Frase por frase","Refaz só a que errou","roxo"),
("E ouça tudo com fone. No alto-falante do celular, muito erro passa batido.","confere","Ouça com fone",["Sotaque do Brasil","Nenhuma palavra engolida","Volume igual em todas"]),
("Não copie a voz de outra pessoa sem autorização por escrito. Nem de famoso, nem de amigo.","evite","Não faça",["Clonar voz de famoso","Clonar voz de amigo sem pedir"]),
("Sua tarefa: gere a narração da parte um, frase por frase.","tarefa",["Escolher a voz do Brasil","Gerar por frase","Ouvir com fone"]),
("Na próxima aula, a legenda no tempo da fala.","prox","A legenda","no tempo da fala"))

aula("6.2","Legenda no tempo da fala","Coloque legenda na parte 1 com blocos de até quatro palavras.",
("Muita gente assiste sem som. Sem legenda, essa pessoa vai embora.","titulo","A legenda","no tempo da fala","Módulo 6, aula 2"),
("Legenda boa é curta. De duas a quatro palavras por vez, em letra grande.","fone","Curta e grande","2 a 4 palavras"),
("Uma frase inteira na tela vira leitura. E leitura cansa.","lado","Cansa",["Frase inteira","Letra pequena","Três linhas"],"Prende",["Poucas palavras","Letra grande","Uma linha"]),
("Ela tem que aparecer junto com a voz. Se atrasar meio segundo, já incomoda.","onda","A palavra aparece quando é falada"),
("Cuidado com o lugar. Embaixo ficam os botões e a descrição. No topo, o nome do aplicativo.","evite","Não coloque legenda",["Colada na borda de baixo","Em cima dos botões da direita","No topo da tela"]),
("O meio, um pouco para baixo, é o lugar mais seguro nas três redes.","destaque","No meio","Um pouco abaixo do centro","verde"),
("Use contraste forte. Letra branca com fundo escuro dá para ler em qualquer cena.","antes","Letra fina amarela no fundo claro","Letra grossa branca em faixa escura","Difícil","Fácil"),
("O editor faz a legenda sozinho, mas em alguns isso é só do plano pago. Confira antes.","ferr","Legenda automática","No editor de vídeo","Digitar na mão, bloco por bloco","O editor escreve sozinho"),
("E sempre leia tudo. Legenda automática erra nome próprio e troca palavra parecida.","confere","Leia a legenda inteira",["Nomes próprios","Números","Acentos","Palavras trocadas"]),
("Sua tarefa: coloque a legenda na parte um, com blocos curtos.","tarefa",["Blocos de até 4 palavras","Letra grande no meio","Ler tudo antes"]),
("Na próxima aula, a gente monta e exporta.","prox","Montar, exportar","e conferir"))

aula("6.3","Montar, exportar e conferir","Exporte o primeiro vídeo e passe a lista de conferência.",
("Você já tem roteiro, cenas, voz e legenda. Agora é juntar.","titulo","Montar, exportar","e conferir","Módulo 6, aula 3"),
("Siga sempre esta ordem. Primeiro a voz, depois as cenas, a legenda, e por último a música.","passos","A ordem da montagem",["Voz","Cenas","Legenda","Música"]),
("A voz vem primeiro porque é ela que manda no tempo. As cenas se encaixam nela.","onda","A voz manda no tempo"),
("Corte todo silêncio entre as frases. Um respiro curto basta.","antes","Pausa de 1 segundo entre as frases","Pausa bem curtinha, quase nada","Arrastado","No ritmo"),
("A música fica bem baixa. Se você precisa se esforçar para ouvir a voz, está alta demais.","alerta","Música baixinha","A voz sempre ganha"),
("Use só música liberada, da biblioteca do próprio editor ou da rede.","evite","Música que derruba vídeo",["Hit do momento sem licença","Trilha de filme","Áudio tirado de outro vídeo"]),
("Na hora de exportar, use estes ajustes.","confere","Ajustes de exportação",["Em pé, 1080 por 1920","30 quadros por segundo","Arquivo MP4","Menos de 1 minuto"]),
("Agora, assista no celular, do começo ao fim, como se fosse outra pessoa.","fone","Assista no celular","Até o fim"),
("Passe esta lista. Se falhar um item, volte e conserte.","confere","Antes de postar",["O começo prende","A voz está clara","A legenda está certa","Não tem marca d'água","O final chama para algo"]),
("Pronto. Você tem o primeiro vídeo feito do zero.","destaque","Primeiro vídeo pronto","Do zero ao fim","verde"),
("Sua tarefa: exporte, assista no celular, e passe a lista.","tarefa",["Montar na ordem","Exportar","Passar a lista"]),
("No próximo módulo, a gente liga a automação.","prox","Agendar a tarefa","que se repete"))

aula("7.1","Agendar a tarefa que se repete","Agende uma tarefa diária em modo de aprovação.",
("Até aqui, você apertou os botões. Agora, a inteligência artificial vai trabalhar no horário marcado.","titulo","Agendar a tarefa","que se repete","Módulo 7, aula 1"),
("Uma tarefa agendada é um pedido que acorda sozinho. Você escreve uma vez, e ela roda todo dia.","relogio",[10,14,18]),
("Isso costuma ser do plano pago. Confira se a sua ferramenta tem.","ferr","Tarefa agendada","Um pedido com hora marcada","Em geral, não tem","Roda sozinha todo dia"),
("Preste atenção num detalhe. A tarefa não lembra da sua conversa. Ela só sabe o que está escrito nela.","alerta","Ela não lembra de nada","Escreva tudo no pedido"),
("Então, coloque tudo: conta, tema, regras, e onde estão os vídeos.","lista","A tarefa precisa dizer",["Em qual conta postar","Onde está o vídeo do dia","Qual legenda usar","O que fazer se der erro"]),
("Um exemplo de pedido para a tarefa das dez da manhã.","pedido","Todo dia, às 10h de Brasília:\n1. Pegue o próximo vídeo da pasta [prontos].\n2. Confira se ele ainda não foi postado.\n3. Publique em [@seucanal], com a legenda do arquivo.\n4. Me avise com o link. Se der erro, não tente de novo: me avise."),
("Repare no passo dois. Sem ele, o mesmo vídeo pode sair duas vezes.","destaque","Já foi postado?","Conferir evita vídeo repetido","sol"),
("Deixe vídeos prontos com antecedência. Uma semana de folga salva você num dia ruim.","calend","1 semana pronta",3),
("Na primeira semana, em vez de publicar, peça para ela só preparar e mostrar para você.","passos","Do seguro ao automático",["Semana 1: você aprova","Semana 2: aprova e observa","Semana 3: automático"]),
("Sua tarefa: agende a primeira tarefa, no modo de aprovação.","tarefa",["Escrever o pedido completo","Agendar um horário","Deixar no modo aprovação"]),
("Na próxima aula, como conferir sem perder tempo.","prox","Conferir antes","de ir ao ar"))

aula("7.2","Conferir antes de ir ao ar","Crie seu prompt de juiz e reprove pelo menos um vídeo.",
("Automático não quer dizer sem controle. Vamos montar uma conferência rápida.","titulo","Conferir antes","de ir ao ar","Módulo 7, aula 2"),
("A ideia é separar papéis. Quem cria não é quem aprova.","lado","Quem cria",["Escreve","Monta","Se apaixona"],"Quem julga",["Procura erro","Dá nota","Reprova"],1),
("Então, use um segundo pedido, que só serve para procurar defeito.","pedido","Você é um juiz exigente. Não elogie.\nAvalie este vídeo de 0 a 10 em:\n- gancho dos 3 primeiros segundos\n- clareza da voz e da legenda\n- erros de fato ou de português\n- uso de coisa de outras pessoas\nNota menor que 8 em qualquer item: reprovado. Diga o motivo."),
("Se reprovar, o vídeo volta para a correção, com o motivo escrito.","resposta","Reprovado. O gancho só aparece no segundo 5, e a legenda tem um erro: concerto no lugar de conserto."),
("Mas a inteligência artificial não enxerga tudo. Você ainda precisa olhar por um minuto.","confere","Seu minuto de conferência",["Assistir inteiro, com som","Ler a legenda do post","Ver a conta e o horário"]),
("Existe assunto que você nunca deixa no automático. Saúde, dinheiro, notícia, e qualquer coisa com pessoa real.","evite","Nunca no automático",["Saúde e remédio","Dinheiro e investimento","Notícia e política","Pessoas reais"]),
("Uma notícia triste também muda tudo. Num dia de tragédia, um vídeo engraçado pega mal. Saiba como pausar.","tela","Suas tarefas",["Vídeo das 10h","Vídeo das 14h","Vídeo das 18h","Pausar tudo"],3),
("Descubra hoje onde fica o botão de pausar. Não espere precisar dele.","alerta","Ache o botão de pausa","Antes de precisar"),
("Sua tarefa: passe o juiz em três vídeos, e conserte o que ele reprovar.","tarefa",["Rodar o juiz em 3 vídeos","Consertar o reprovado","Achar o botão de pausa"]),
("Na próxima aula, o que fazer quando algo falha.","prox","O que fazer","quando falha"))

aula("7.3","O que fazer quando falha","Salve a lista de verificação e faça um teste de falha.",
("Um dia, vai falhar. E tudo bem. Quem tem um plano resolve em cinco minutos.","titulo","O que fazer","quando falha","Módulo 7, aula 3"),
("Quase todo erro é um destes quatro.","evite","Os 4 erros mais comuns",["A conexão com a rede caiu","O vídeo está no formato errado","O limite do plano acabou","A rede está fora do ar"]),
("Primeiro, a conexão. As permissões vencem de tempos em tempos. Entre no serviço, e conecte de novo.","tela","Conexões",["Instagram: caiu","TikTok: ok","YouTube: ok"],0),
("Segundo, o formato. Confira se o vídeo abre no seu celular, e se está em pé.","confere","O arquivo está bom?",["Abre no celular","Está em pé","É MP4","Tem som"]),
("Terceiro, o limite. Veja no painel se a cota do mês acabou.","destaque","Acabou a cota?","Veja o painel do plano","sol"),
("Quarto, a rede. Se está fora do ar para todo mundo, espere. Não é culpa sua.","alerta","Rede fora do ar","Espere voltar"),
("Antes de tentar de novo, abra o perfil. Às vezes, o vídeo saiu, e só o aviso falhou.","alerta","Olhe o perfil antes","Para não postar duas vezes"),
("Se não achar o motivo, peça ajuda assim.","pedido","A postagem das [10h] falhou.\nEsta foi a mensagem de erro: [cole aqui].\nNão tente postar de novo.\nMe diga a causa mais provável e o que eu verifico primeiro."),
("Guarde sempre dois vídeos de reserva, que servem para qualquer dia.","fone","Vídeo de reserva","Sempre 2"),
("E se perder um dia, siga em frente. Não poste cinco de uma vez para compensar.","destaque","Perdeu um dia?","Siga no próximo horário","verde"),
("Sua tarefa: separe dois vídeos de reserva, e salve essa lista.","tarefa",["Salvar os 4 erros","Separar 2 vídeos de reserva","Testar a reconexão"]),
("No último módulo, a gente melhora o que já funciona.","prox","Responder comentários","com a IA"))

aula("8.1","Responder comentários com a IA","Responda dez comentários usando o prompt e o seu jeito de falar.",
("Comentário é conversa. Quem responde ganha seguidor, ideia e cliente.","titulo","Responder comentários","com a IA","Módulo 8, aula 1"),
("Responda principalmente na primeira hora. É quando o vídeo está sendo testado pela rede, e as pessoas ainda estão por perto.","destaque","A primeira hora","É quando mais vale responder"),
("Resposta boa continua a conversa. Resposta ruim encerra.","lado","Encerra",["Obrigado!","Só um coração"],"Continua",["Responde a dúvida","Faz uma pergunta"]),
("Veja um exemplo.","coment","Marina","Dá para fazer sem forno?","Dá, sim! Na frigideira, com tampa, uns 8 minutos. Você tem tampa que veda bem?"),
("O prompt para isso.","pedido","Leia os comentários novos do meu último vídeo.\nPara cada um, sugira uma resposta de até 2 frases.\nTom: [simpático e direto].\nNão invente informação.\nSepare os que eu devo responder pessoalmente."),
("Alguns comentários são delicados. Reclamação, problema de saúde, briga: esses são seus, não da máquina.","evite","Responda você mesmo",["Reclamação de cliente","Assunto de saúde","Crítica pesada"]),
("Crítica educada merece resposta. Ofensa, você oculta, e segue a vida.","lista","Crítica ou ofensa?",["Crítica: agradeça e responda","Dúvida: explique","Ofensa: oculte e siga"]),
("Se for usar o direct, respeite a regra. No Instagram, a resposta automática só vale até vinte e quatro horas depois que a pessoa escreveu.","alerta","Direct tem prazo","24 horas depois da mensagem dela"),
("E não mande mensagem para quem não pediu. Isso se chama espã, e pode bloquear a conta.","evite","Isso é spam",["Mensagem para quem não pediu","O mesmo texto para todo mundo"]),
("Cada pergunta repetida é uma ideia de vídeo. Anote.","fone","Você perguntou","Novo vídeo"),
("Sua tarefa: responda dez comentários hoje.","tarefa",["Rodar o prompt","Ajustar com o seu jeito","Anotar 3 perguntas"]),
("Na próxima aula, os números que importam.","prox","Ler os números","que importam"))

aula("8.2","Ler os números que importam","Anote três números dos seus últimos dez vídeos.",
("Tem muito número na tela. Mas só alguns dizem o que fazer amanhã.","titulo","Ler os números","que importam","Módulo 8, aula 2"),
("Curtida é gostosa de ver, mas engana. Olhe estes três.","partes",["Quem ficou","Quem compartilhou","Quem seguiu"],""),
("O primeiro é a retenção: quanto do vídeo as pessoas assistem. Se cai no começo, o problema é o gancho.","curva",0),
("Se a linha segura, repita aquele tipo de começo.","curva",1),
("O segundo é compartilhamento e salvamento. A pessoa só faz isso quando o vídeo foi útil, ou mexeu com ela.","destaque","Salvou e mandou","É o melhor elogio","roxo"),
("O terceiro é quantos seguiram depois do vídeo. Ele mostra se o tema combina com o canal.","destaque","Seguiu depois?","O tema combina com o canal","verde"),
("Compare vídeos entre si, e nunca um vídeo sozinho. Dez é um bom número para começar.","calend","Compare 10 vídeos",2),
("Peça a análise assim.","pedido","Veja meus últimos [10] vídeos.\nMostre em tabela: visualizações, retenção, compartilhamentos e novos seguidores.\nO que os 3 melhores têm em comum?\nO que os 3 piores têm em comum?\nDiga também o que os dados não permitem concluir."),
("Aquela última linha é importante. Com poucos vídeos, muita coisa é só sorte.","alerta","Pode ser sorte","Com poucos vídeos, desconfie"),
("E um vídeo fraco não é fracasso. É informação barata.","destaque","Vídeo fraco ensina","Anote o motivo e siga","sol"),
("Sua tarefa: anote os três números dos últimos vídeos.","tarefa",["Retenção","Compartilhar e salvar","Novos seguidores"]),
("Na última aula, a gente usa isso para melhorar o pedido.","prox","Ajustar o pedido","com o que funcionou"))

aula("8.3","Ajustar o pedido com o que funcionou","Reescreva seu pedido e escolha a única mudança da próxima semana.",
("Última aula. Agora, você fecha o ciclo: o que deu certo entra no pedido.","titulo","Ajustar o pedido","com o que funcionou","Módulo 8, aula 3"),
("O seu canal melhora em volta desta roda. Postar, medir, ajustar, e postar de novo.","passos","A roda que não para",["Postar","Medir","Ajustar","Repetir"]),
("A regra mais importante: mude uma coisa por semana. Se mudar cinco, você não sabe qual funcionou.","destaque","Uma mudança por semana","Uma só","coral"),
("Por exemplo. Nesta semana, só o gancho. Na outra, só o horário.","lado","Mudar tudo",["Gancho, voz, tema e hora","Não dá para saber o que ajudou"],"Mudar um",["Só o gancho","Resultado claro"]),
("Coloque no pedido o que você aprendeu, com exemplo real.","pedido","O que funcionou até agora:\n- Ganchos que começam com um erro comum.\n- Vídeos de até 35 segundos.\nO que não funcionou:\n- Lista com mais de 3 itens.\nUse isso nos próximos [7] vídeos. Nesta semana, mude só [o gancho]."),
("Guarde as versões antigas do pedido. Se piorar, é só voltar.","lista","Guarde as versões",["Pedido 1: primeira semana","Pedido 2: gancho novo","Pedido 3: horário novo"]),
("Uma vez por mês, limpe. Pedido comprido demais confunde a inteligência artificial.","alerta","Limpe todo mês","Tire regra que não serve mais"),
("Olha tudo que você construiu: as contas, o pedido, os prompts, os vídeos e a automação.","confere","Você já tem",["Contas ligadas à IA","Um pedido completo","Prompts prontos","Uma semana agendada"]),
("Não existe garantia de viralizar. Existe constância, e aprender um pouco a cada vídeo.","destaque","Constância","Um pouco melhor por vídeo","verde"),
("Sua última tarefa: escreva a versão dois do seu pedido.","tarefa",["Juntar o que funcionou","Escolher 1 mudança","Rodar por 7 dias"]),
("Parabéns por chegar até aqui. Agora, é com você. Bons vídeos!","equipe","Parabéns! Agora é com você"))

A["1.1"]={"titulo":"O que cada ferramenta faz","tarefa":"Escreva o tema do seu canal e quantos vídeos você quer por dia. Você vai usar isso no seu primeiro pedido.","falas":[{"t":t} for t in """Oi! Nesta aula você vai entender quais ferramentas fazem um vídeo nascer e ir ao ar sozinho.
Pensa numa pequena equipe. Cada ferramenta é uma pessoa, com uma função só.
A primeira é quem comanda. É a inteligência artificial com quem você conversa.
Você escreve o pedido, e ela faz o roteiro, organiza as tarefas e chama as outras.
A segunda cria as imagens e as cenas em movimento.
A terceira é a voz. Ela lê o roteiro e grava a narração.
A quarta monta tudo. Junta cena, voz, legenda e música.
E a quinta é a ponte com as suas redes. É ela que deixa a inteligência artificial postar no Instagram, no TikTok e no YouTube.
Olha o caminho completo. Você pede. A equipe trabalha. E o vídeo aparece no horário que você marcou.
Agora, a dúvida de todo mundo. Precisa pagar?
Para aprender e testar, não. Quase todas têm uma versão grátis.
Só que o grátis tem limite. O vídeo pode sair com marca d'água, e a voz pode não ter licença para uso comercial.
E para a tarefa rodar sozinha, todo dia, normalmente é preciso um plano pago.
Por isso, a regra é simples. Comece no grátis. Só pague quando a ferramenta travar o seu caminho.
Vamos ver como é um pedido de verdade.
Crie três vídeos por dia, no estilo dorama, e poste no Instagram às dez da manhã, às duas da tarde e às seis da tarde.
Viu? Quantos, sobre o quê, onde e a que horas. São essas quatro informações que a inteligência artificial precisa.
Sua tarefa agora: escreva num papel o tema do seu canal e quantos vídeos você quer por dia.
Na próxima aula, a gente escolhe entre grátis e paga, ferramenta por ferramenta. Até já!""".split("\n")]}
# A voz lê do jeito que se fala; a legenda mostra do jeito que se escreve.
ESCRITA={"espã":"spam","Uíndisor":"Windsor","pê tê bê érre":"PT-BR","eme pê quatro":"MP4","dois dê":"2D"}
def legenda(t):
    for a,b in ESCRITA.items(): t=t.replace(a,b)
    return t
