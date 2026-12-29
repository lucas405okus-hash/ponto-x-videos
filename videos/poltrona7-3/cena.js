const QUEM={
 nina:{fem:1,pele:'#f2c4a4',peleEsc:'#d79a7c',cabelo:'#4a2a2e',cabeloEsc:'#2e181f',brilho:'#9a5f5c',olho:'#6b3a22',olhoClaro:'#c98448',labio:'#c24a5c',roupa:'#2c3f7a',roupaEsc:'#1f2d5c',blusa:'#e8ecff',presilha:'#ffd27a',pisca:1.1},
 davi:{pele:'#e3ab84',peleEsc:'#bd7f5c',cabelo:'#1f2233',cabeloEsc:'#12141f',brilho:'#56608a',olho:'#2f4a4c',olhoClaro:'#7fb0a6',labio:'#a55548',roupa:'#4b4654',roupaEsc:'#35313d',blusa:'#c9b79c',pisca:2.6}};
QUEM.antes={...QUEM.nina,curto:1,presilha:0}; // Nina cinco anos atrás, nos desenhos
FALAS.forEach((f,i)=>{f.dono=f.voz==='faber'?'davi':i===7?'nina':'';f.pensa=!f.dono});
const O={parado:1,semBanco:1};
const CENAS=[
 {f:0,fundo:'onibus',of:O,gente:[{quem:'nina',x:540,y:850,s:1.26,exp:'choro'}],cam:[1,1.14,0,0]},
 {f:1,fundo:'onibus',of:O,obj:{tipo:'volante'},semEscurecer:1,cam:[1,1.06,0,0]},
 {f:2,fundo:'onibus',of:O,gente:[{quem:'nina',x:270,y:900,s:.9,exp:'choro',olhar:1},{quem:'davi',x:790,y:870,s:.92,exp:'triste',olhar:-1}],cam:[1,1.1,0,0]},
 {f:3,fundo:'onibus',of:O,gente:[{quem:'davi',x:540,y:850,s:1.2,exp:'triste',olhar:-.5}],cam:[1,1.14,0,0]},
 {f:4,fundo:'onibus',of:O,gente:[{quem:'nina',x:540,y:850,s:1.22,exp:'serio',olhar:.8}],cam:[1.04,1.14,0,0]},
 {f:5,fundo:'onibus',of:{sete:1},gente:[{quem:'davi',x:770,y:860,s:.74,exp:'surpreso',olhar:-1}],cam:[1.02,1.1,0,0]},
 {f:6,fundo:'ponto',gente:[{quem:'davi',x:720,y:900,s:.62,exp:'triste',olhar:-.8},{quem:'nina',x:350,y:930,s:.6,exp:'triste',olhar:.8}],cam:[1,1.12,0,0],chuva:.35},
 {f:7,fundo:'ponto',gente:[{quem:'nina',x:540,y:850,s:1.22,exp:'choro',olhar:.6}],cam:[1,1.12,0,0],chuva:.3},
 {f:8,fundo:'ponto',gente:[{quem:'davi',x:540,y:850,s:1.24,exp:'surpreso'}],cam:[1.02,1.18,0,0],chuva:.3},
 {f:9,fundo:'ponto',obj:{tipo:'maos',a:'davi',b:'nina'},cam:[1,1.14,0,0]},
 {f:10,fundo:'manha',luz:['rgba(255,170,120,.22)','rgba(255,235,180,.25)'],gente:[{quem:'davi',x:770,y:880,s:.95,exp:'sorriso',olhar:-.9},{quem:'nina',x:310,y:930,s:.93,exp:'sorriso',olhar:.9}],cam:[1,1.1,0,0]}
];
