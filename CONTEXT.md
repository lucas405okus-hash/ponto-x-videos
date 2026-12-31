# Curtas 3D (@pontox_001)
Séries: 10h Zeca (triste com final feliz), 14h Louro Juca (humor), 18h Tuca e Lata (mistério, continua amanhã). Vertical 1080x1920, 35 a 42 s, legenda queimada. Personagens originais, sem pessoa real nem personagem conhecido.

**Só produza história que esteja em historias/aprovadas/** (média do júri 8 ou mais; regras em historias/JURI4.md e GUIA.md). Sem aprovação, não renderize.

| Etapa | Leia | Saída |
|---|---|---|
| 1 roteiro | falas.json, ep1.env, roteiro.py | tempos e falas |
| 2 voz | voz.py | ramo curta-saida, ep1/voz |
| 3 personagem | zeca.py (mao.py só no abraço) | malha e pelo |
| 4 cenas | cena.py, rodar.sh, ep1.env | curta-saida, ep1/zeca_*.png |
| 5 som | som.py | trilha e efeitos |
| 6 montagem | montar.py, roteiro.py | saida/zeca-ep1.mp4 |

poly.py, flor.py, mov.py e pos.py são apoio: abra só se der erro neles. Mudar ep1.env dispara o render das cenas listadas em .github/workflows/ep1.yml; mudar voz.py ou falas.json dispara a voz.

## Regras de economia (valem em todo projeto)
1. Leia só este arquivo e os que a tabela indicar para a sua etapa. Não varra o repositório.
2. Antes de escrever: precisa existir? já existe aqui? dá para fazer com uma linha ou com o que já está instalado? Só então escreva, o mínimo que funciona. Nunca corte validação, segurança, tratamento de erro nem teste.
3. Mudou algo pequeno? Refaça e confira só aquilo.
4. Quem planeja e confere é o modelo principal; construção vai para Sonnet; tarefa miúda e repetitiva vai para Haiku. Um ou dois ajudantes por vez.
5. Relatório de ajudante: até 10 linhas, sem colar código nem registro.


## Velocidade (o dono reclamou da demora em 31/12)
- Até 8 tarefas do Actions em paralelo; nenhuma acima de 25 min: divida por pose.
- Plano principal em qualidade final; poses (rabo, bico, mão, piscada) só na região recortada, com menos amostras.
- Uma rodada de prévia de todos os planos juntos, uma rodada final. Conserto só do que estiver errado de verdade.
- Reaproveite cenário, câmera e pose que já existem antes de criar outro. Na escolha das histórias, no máximo 2 cenários e 2 objetos novos.
