const QUEM={
 nina:{fem:1,pele:'#f2c4a4',peleEsc:'#d79a7c',cabelo:'#4a2a2e',cabeloEsc:'#2e181f',brilho:'#9a5f5c',olho:'#6b3a22',olhoClaro:'#c98448',labio:'#c24a5c',roupa:'#2c3f7a',roupaEsc:'#1f2d5c',blusa:'#e8ecff',presilha:'#ffd27a',pisca:1.1},
 davi:{pele:'#e3ab84',peleEsc:'#bd7f5c',cabelo:'#1f2233',cabeloEsc:'#12141f',brilho:'#56608a',olho:'#2f4a4c',olhoClaro:'#7fb0a6',labio:'#a55548',roupa:'#4b4654',roupaEsc:'#35313d',blusa:'#c9b79c',pisca:2.6}};
QUEM.antes={...QUEM.nina,curto:1,presilha:0}; // Nina cinco anos atrás, nos desenhos
FALAS.forEach((f,i)=>{f.pensa=f.voz==='dora'});
const CENAS=[
 {f:0,fundo:'onibus',gente:[{quem:'davi',x:560,y:850,s:1.12,exp:'triste',olhar:-.6}],cam:[1,1.14,0,0]},
 {f:1,fundo:'onibus',of:{sete:1},gente:[{quem:'davi',x:770,y:860,s:.74,exp:'serio',olhar:-1}],cam:[1.02,1.12,-40,0]},
 {f:2,fundo:'onibus',of:{semBanco:1},obj:{tipo:'espelho',quem:'davi',exp:'triste'},cam:[1,1.12,0,0]},
 {f:3,fundo:'onibus',of:{parado:1},obj:{tipo:'caderno',pag:'fechado'},cam:[.9,1,0,0]},
 {f:4,fundo:'onibus',of:{parado:1,semBanco:1},gente:[{quem:'nina',x:540,y:850,s:1.2,exp:'medo'}],cam:[1,1.16,0,0]},
 {f:5,fundo:'onibus',of:{parado:1},obj:{tipo:'caderno',pag:'rostos',a:'antes'},cam:[1,1.12,0,0]},
 {f:6,fundo:'onibus',of:{parado:1,semBanco:1},gente:[{quem:'nina',x:540,y:850,s:1.24,exp:'serio',olhar:.7}],cam:[1.04,1.12,30,0]},
 {f:7,fundo:'onibus',of:{parado:1},obj:{tipo:'caderno',pag:'maos',a:'antes',b:'davi'},cam:[1,1.16,0,-30]},
 {f:9,fundo:'ponto',gente:[{quem:'davi',x:540,y:860,s:1.12,exp:'choro'}],cam:[.98,1.26,0,0],chuva:.35}
];
