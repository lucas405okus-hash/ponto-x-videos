// Motor das aulas: desenha cada quadro a partir do tempo, sempre igual.
const W=document.getElementById('c').width,H=document.getElementById('c').height,C={tinta:'#0d1530',azul:'#1d4ed8',claro:'#f0f4ff',linha:'#cfdaf7',cinza:'#515b78',sol:'#ffc93c',coral:'#ff6b57',verde:'#17a673',rosa:'#e85d9b',roxo:'#7c5ce0'};
const cv=document.getElementById('c'),g=cv.getContext('2d');
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k,sv=x=>{x=cl(x);return x*x*(3-2*x)};
const mola=x=>x<=0?0:x>=1?1:1-Math.pow(2,-9*x)*Math.cos(x*9);          // entra com um pulinho
const ent=(u,d=0,t=.6)=>mola((u-d)/t);
const F=(t,p=800)=>`${p} ${t}px Inter,Figtree,sans-serif`;
const cx=(x,y,w,h,r,f,s,l=4)=>{g.beginPath();g.roundRect(x,y,w,h,r);if(f){g.fillStyle=f;g.fill()}if(s){g.strokeStyle=s;g.lineWidth=l;g.stroke()}};
const bola=(x,y,r,f)=>{g.fillStyle=f;g.beginPath();g.arc(x,y,Math.max(0,r),0,7);g.fill()};
const linha=(p,c,l=6)=>{g.strokeStyle=c;g.lineWidth=l;g.lineCap=g.lineJoin='round';g.beginPath();p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.stroke()};
const txt=(s,x,y,t=32,c=C.tinta,al='left',p=800)=>{g.font=F(t,p);g.fillStyle=c;g.textAlign=al;g.textBaseline='alphabetic';g.fillText(s,x,y)};
const em=(x,y,s,f,r=0)=>{if(s<=.001)return;g.save();g.translate(x,y);g.rotate(r);g.scale(s,s);f();g.restore()};
const quebra=(s,l,t,p)=>{g.font=F(t,p);const o=[];let a='';for(const w of s.split(' ')){if(a&&g.measureText(a+' '+w).width>l){o.push(a);a=w}else a=a?a+' '+w:w}o.push(a);return o};
const visto=(x,y,s=1,c=C.verde)=>em(x,y,s,()=>linha([[-12,0],[-3,10],[15,-12]],c,8));
const sombra=(x,y,w)=>{g.fillStyle='#0d15301c';g.beginPath();g.ellipse(x,y,w,w*.13,0,0,7);g.fill()};
const icones={
 comando(){cx(-26,-24,52,38,10,'#fff');linha([[-8,14],[-14,26],[4,14]],'#fff',6);[-12,0,12].forEach(x=>bola(x,-5,4,C.azul))},
 cena(){cx(-28,-22,56,44,8,'#fff');bola(12,-8,6,C.sol);g.fillStyle=C.rosa;g.beginPath();g.moveTo(-24,18);g.lineTo(-6,-8);g.lineTo(6,8);g.lineTo(12,0);g.lineTo(24,18);g.fill()},
 voz(){cx(-10,-28,20,36,10,'#fff');linha([[-18,-6],[-16,8],[0,14],[16,8],[18,-6]],'#fff',5);linha([[0,14],[0,26]],'#fff',5)},
 monta(){cx(-28,-8,56,32,6,'#fff');em(-28,-12,1,()=>{cx(0,-12,56,12,4,'#fff')},-.22);[-14,2,18].forEach(x=>linha([[x-4,-4],[x+2,4]],C.verde,4))},
 ponte(){linha([[-28,18],[28,18]],'#fff',6);linha([[-24,18],[-12,-8],[0,-14],[12,-8],[24,18]],'#fff',5);bola(0,-14,7,'#fff')}};
// robô da turma. o: cor, icone, olho (-1..1), boca (0..1), braço esquerdo e direito em radianos
function robo(x,y,s,t,o={}){const p=Object.assign({cor:C.azul,boca:0,olho:0,be:.35,bd:-.35,pulo:0},o);const re=Math.sin(t*2+x)*3;
 sombra(x,y,78*s*(1-p.pulo*.3));
 em(x,y-p.pulo*60*s,s,()=>{
  linha([[-28,-62],[-30,-8]],C.tinta,14);linha([[28,-62],[30,-8]],C.tinta,14);cx(-50,-14,34,14,7,C.tinta);cx(16,-14,34,14,7,C.tinta);
  g.translate(0,re);
  const br=(l,a)=>{const bx=l*70,by=-150,m=[bx+l*Math.cos(a)*38,by+Math.sin(a)*38+16],f=[m[0]+l*Math.cos(a*1.6)*36,m[1]+Math.sin(a*1.6)*36];linha([[bx,by],m,f],C.tinta,13);bola(f[0],f[1],13,p.cor)};
  br(-1,p.be);br(1,p.bd);
  cx(-74,-250,148,196,34,p.cor);cx(-74,-250,148,196,34,null,'#0d153022',4);
  cx(-58,-232,116,98,22,C.tinta);
  const pis=(t*1.0+x*.01)%3.7<.13?.12:1;
  [-24,24].forEach(k=>em(k+p.olho*8,-190,1,()=>{g.scale(1,pis);bola(0,0,11,'#fff');bola(p.olho*3,1,4.5,C.tinta)}));
  if(p.boca>.08){g.fillStyle='#fff';g.beginPath();g.ellipse(p.olho*6,-158,13,2+p.boca*11,0,0,7);g.fill()}else{g.strokeStyle='#fff';g.lineWidth=5;g.lineCap='round';g.beginPath();g.arc(p.olho*6,-166,13,.35,Math.PI-.35);g.stroke()}
  if(p.icone)em(0,-94,1,icones[p.icone]);else{g.fillStyle='#fff';g.beginPath();g.moveTo(-13,-116);g.lineTo(19,-96);g.lineTo(-13,-76);g.fill()}
  linha([[0,-250],[0,-272]],C.tinta,6);bola(0,-278,9,C.sol);
 })}
// cena de exemplo dentro de um vídeo vertical
function cena(x,y,w,h,t){g.save();g.beginPath();g.roundRect(x,y,w,h,18);g.clip();const s=g.createLinearGradient(0,y,0,y+h);s.addColorStop(0,'#1c2a5e');s.addColorStop(.6,'#5b4090');s.addColorStop(1,'#ef8a80');g.fillStyle=s;g.fillRect(x,y,w,h);
 bola(x+w*.75,y+h*.2,w*.12,'#ffe9b8');for(let i=0;i<8;i++){const bx=x+((i*w*.2-t*8)%(w*1.6)+w*1.6)%(w*1.6)-w*.3,bh=h*(.32+(i*37%20)/100);g.fillStyle='#141b40';g.fillRect(bx,y+h-bh,w*.17,bh);for(let k=0;k<5;k++){g.fillStyle=(i+k)%3?'#ffcf6b':'#2a3468';g.fillRect(bx+w*.04,y+h-bh+12+k*20,w*.06,9)}}
 const pes=(px,c,b)=>{g.fillStyle=c;g.beginPath();g.ellipse(px,y+h,w*.2,h*.27,0,Math.PI,0);g.fill();g.fillStyle='#f2bd9a';g.fillRect(px-w*.035,y+h*.68,w*.07,h*.08);bola(px,y+h*.64,w*.1,'#f2bd9a');g.fillStyle=b;g.beginPath();g.arc(px,y+h*.625,w*.112,Math.PI*.95,Math.PI*2.05);g.fill()};
 pes(x+w*.34,'#d43f55','#2b1420');pes(x+w*.68+Math.sin(t)*3,'#27406e','#161019');g.restore()}
function celular(x,y,w,t,f){const h=w*1.78;cx(x-9,y-9,w+18,h+18,26,C.tinta);if(f)f(x,y,w,h);else cena(x,y,w,h,t)}
function balao(x,y,w,h,c='#fff',lado=-1){cx(x,y,w,h,22,c);g.fillStyle=c;g.beginPath();const b=lado<0?x+40:x+w-40;g.moveTo(b-14,y+h-2);g.lineTo(b+lado*22,y+h+26);g.lineTo(b+16,y+h-2);g.fill()}
function fundo(t,k=0){g.fillStyle=C.claro;g.fillRect(0,0,W,H);g.fillStyle='#e2eafe';g.beginPath();g.arc(1080,120,260,0,7);g.fill();g.beginPath();g.arc(140,520,180,0,7);g.fill();g.fillStyle='#dbe5fd';g.fillRect(0,560,W,160);linha([[0,560],[W,560]],C.linha,3)}
const equil=(s,l,t,p)=>{const q=quebra(s,l,t,p);if(q.length<2)return q;let r=q,m=l;while((m-=20)>120){const z=quebra(s,m,t,p);if(z.length>q.length||z.some(a=>g.measureText(a).width>l))break;r=z}return r};
function legenda(s,u,d){const p=equil(s,980,28,700),pg=Math.ceil(p.length/2),i=Math.min(pg-1,Math.floor(cl(u/d)*pg)),l=p.slice(i*2,i*2+2);const h=l.length*38+22;g.font=F(28,700);const w=Math.max(...l.map(a=>g.measureText(a).width))+48;cx(W/2-w/2,H-22-h,w,h,14,C.tinta);l.forEach((a,k)=>txt(a,W/2,H-22-h+42+k*38,28,'#fff','center',700))}
let DAD;function carregar(d){DAD=d;let t=0.4;d.falas.forEach(f=>{f.ini=t;t+=f.dur+(f.pausa??.35);f.fim=t});DAD.total=t+.8;return DAD.total}
function quadro(t){const i=Math.max(0,DAD.falas.findIndex(f=>t<f.fim)<0?DAD.falas.length-1:DAD.falas.findIndex(f=>t<f.fim)),f=DAD.falas[i],u=Math.max(0,t-f.ini),boca=DAD.boca[Math.floor(t*DAD.fps)]||0;
 fundo(t);const gr=cenas[f.cena??i],ini=DAD.falas[f.desde??i].ini;const a=sv((t-ini+.12)/.3);
 g.save();g.globalAlpha=a;g.translate(0,(1-a)*16);gr(t,u,f.dur,boca,t-ini);g.restore();
 // marca e progresso
 cx(40,32,20,29,5,C.azul);g.fillStyle='#fff';g.beginPath();g.moveTo(47,40);g.lineTo(56,46.5);g.lineTo(47,53);g.fill();txt(DAD.titulo,72,54,20,C.cinza,'left',700);
 cx(0,H-6,W,6,0,'#c3d1f6');cx(0,H-6,W*cl(t/DAD.total),6,0,C.azul);
 if(u<f.dur+.25&&t>=f.ini)legenda(f.t,u,f.dur)}
