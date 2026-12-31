# Um episodio = este arquivo (tempos, cenas, falas, gestos). montar.py e som.py leem daqui.
DUR=33.4
# cena (quadros), inicio, fim, camera: zoom0, zoom1, centro
CENAS=[('close',0,3.7,1.02,1.09,(.55,.45)),('boteco',3.7,7.9,1.06,1.16,(.5,.35)),('vazio',7.9,11.6,1.08,1.14,(.5,.52)),
       ('boteco',11.6,13.9,1.30,1.36,(.52,.30)),('close',13.9,16.3,1.10,1.16,(.58,.45)),('calado',16.3,20.3,1.03,1.10,(.5,.42)),
       ('mao',20.3,24.5,1.02,1.10,(.56,.45)),('dedura',24.5,33.4,1.03,1.12,(.55,.40))]
# wav: inicio, legendas (uma por trecho entre pausas; | quebra a linha)
FALAS={'1':(.50,['Eu não sou fofoqueiro.','Eu só moro no balcão.']),'2':(4.0,['Ontem, o Seu Nelson|pediu um café e falou:','“Hoje eu pago.”']),
'3':(8.9,['Eu ri tanto|que caí do poleiro.']),'4':(11.9,['Aí entrou a mulher dele|e perguntou:','“Juca, meu marido|passou aqui?”']),
'5':(16.8,['Eu sou profissional.','Fiquei quieto.']),'6':(21.4,['Ela mostrou um amendoim.']),'7':(26.6,['Mesa três.','Camisa azul.','Atrás da planta.'])}
FIM=(30.0,['Você contaria um segredo','pro Juca?'])
PISCA=[1.9,3.2,6.0,13.0,17.9,23.4,28.0,31.2]
SOB=[(1.7,2.9),(6.2,7.4),(14.4,15.7),(27.9,29.2),(30.8,33.4)]
OLHA=(18.9,19.9)      # olho de lado encara a camera
VIRA=(25.1,26.2)      # pausa comica: olha a planta
MAO=20.5              # a mao entra
QUEDA=7.9
VOZ='pm_santa'
CORTES={'5':[1.21],'7':[.68,1.76]}   # onde a legenda troca, quando a pausa e curta demais para achar sozinha
PAUSA={'7':.35}                      # silencio enfiado em cada corte (ritmo de delacao)
def voz(pasta,k):
    import numpy as np
    from scipy.io import wavfile
    sr,x=wavfile.read(f'{pasta}/{VOZ}_{k}.wav'); x=x/32768.
    if k in PAUSA:
        for c in reversed(CORTES[k]): x=np.insert(x,int(c*sr),np.zeros(int(PAUSA[k]*sr)))
    return sr,x
