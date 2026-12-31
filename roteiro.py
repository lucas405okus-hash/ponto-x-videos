# Tempos do ep2 (montar.py e som.py)
DUR=42.2
CENAS=[('p1',0,4.8),('p2',4.8,10.4),('p3',10.4,14.2),('p4',14.2,17.6),('p5',17.6,23.8),('p6',23.8,28.2),('p7',28.2,32.6),('p8',32.6,35.6),('p9x',35.6,37.1),('p9',37.1,DUR)]
FALAS={'1':(2.55,['Some, praga!']),'2':(5.35,['Toda noite, dez e meia, o Zeca faz','discoteca no portão do Seu Arlindo.']),'3':(11.1,['Aí o Seu Arlindo','começou a ganhar bolo.']),
 '4':(14.9,['E ele jura que é paquera.']),'7':(29.0,['Deus lhe pague essa luz,','viu, Seu Arlindo.'])}
# interruptor: (tempo no plano, aceso). Cada troca = um TEC; no maximo 1,25 piscada por segundo
LUZ={'p1':[(0,0),(.6,1),(1.7,0),(2.3,1),(3.6,0),(4.25,1)],'p2':[(0,0),(.55,1),(1.35,0),(2.15,1),(2.95,0),(3.75,1),(4.55,0),(5.1,1)],
 'p5':[(0,0),(1.3,1),(2.9,0),(4.1,1)],'p6':[(0,1),(.8,0),(1.2,1),(1.6,0),(2.0,1),(2.4,0),(2.8,1),(3.2,0),(3.6,1)]}
CHINELO=(2.3,2.85)          # voo do chinelo no p1
