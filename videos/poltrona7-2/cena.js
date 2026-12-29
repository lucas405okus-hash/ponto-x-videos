const QUEM={
 nina:{fem:1,pele:'#f2c4a4',peleEsc:'#d79a7c',cabelo:'#4a2a2e',cabeloEsc:'#2e181f',brilho:'#9a5f5c',olho:'#6b3a22',olhoClaro:'#c98448',labio:'#c24a5c',roupa:'#2c3f7a',roupaEsc:'#1f2d5c',blusa:'#e8ecff',presilha:'#ffd27a',pisca:1.1},
 davi:{pele:'#e3ab84',peleEsc:'#bd7f5c',cabelo:'#1f2233',cabeloEsc:'#12141f',brilho:'#56608a',olho:'#2f4a4c',olhoClaro:'#7fb0a6',labio:'#a55548',roupa:'#4b4654',roupaEsc:'#35313d',blusa:'#c9b79c',pisca:2.6}};
QUEM.antes={...QUEM.nina,curto:1,presilha:0}; // Nina cinco anos atrás, nos desenhos
FALAS.forEach((f,i)=>{f.dono=f.voz==='faber'?'davi':[1,8].includes(i)?'nina':'';f.pensa=!f.dono});
const O={parado:1,semBanco:1};
const CENAS=[
 {f:0,fundo:'onibus',of:O,gente:[{quem:'davi',x:760,y:870,s:.86,exp:'surpreso',olhar:-1},{quem:'nina',x:270,y:930,s:.9,exp:'medo',olhar:1}],cam:[1,1.1,0,0]},
 {f:1,fundo:'onibus',of:O,gente:[{quem:'nina',x:540,y:850,s:1.2,exp:'serio',olhar:.7}],cam:[1.02,1.12,0,0]},
 {f:2,fundo:'onibus',of:O,gente:[{quem:'davi',x:540,y:850,s:1.18,exp:'triste',olhar:-.6}],cam:[1,1.14,0,0]},
 {f:3,fundo:'onibus',of:O,gente:[{quem:'nina',x:540,y:850,s:1.2,exp:'surpreso',olhar:.6}],cam:[1.06,1.1,0,0]},
 {f:4,fundo:'onibus',of:O,obj:{tipo:'volante'},semEscurecer:1,cam:[1,1.06,0,0]},
 {f:5,fundo:'onibus',gente:[{quem:'davi',x:770,y:860,s:.78,exp:'choro',olhar:-1}],cam:[1.02,1.12,-30,0]},
 {f:6,fundo:'quarto',obj:{tipo:'maos',a:'davi',b:'nina'},cam:[1,1.14,0,0]},
 {f:7,fundo:'onibus',of:O,gente:[{quem:'nina',x:540,y:850,s:1.22,exp:'triste',olhar:.5}],cam:[1,1.1,0,0]},
 {f:9,fundo:'onibus',of:O,gente:[{quem:'davi',x:540,y:850,s:1.2,exp:'serio',olhar:-.9}],cam:[1,1.12,0,0]},
 {f:10,fundo:'onibus',of:O,gente:[{quem:'davi',x:540,y:850,s:1.3,exp:'choro'}],cam:[1.02,1.28,0,0]}
];
