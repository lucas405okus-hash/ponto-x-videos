// Estúdio das historinhas. O cena.js de cada parte define QUEM (personagens) e CENAS (lista de planos).
// Plano: {f:primeira fala do plano (a partir de 0), fundo, gente:[{quem,x,y,s,exp,olhar}], obj, cam:[zoomIni,zoomFim,dx,dy], luz}
const FALAS=window.FALAS,ROT=window.ROT;
const VOZ={dora:'#ffb3c7',faber:'#9fd4ff',alex:'#ffe08a',santa:'#c9f0b0'};
let g=c; // contexto onde os personagens são desenhados
const sorteio=n=>{let s=n*7919+13;return()=>(s=(s*16807)%2147483647)/2147483647};
const elip=(x,y,a,b,r=0)=>{g.beginPath();g.ellipse(x,y,a,b,r,0,7)};
const grad=(x0,y0,x1,y1,...p)=>{const q=c.createLinearGradient(x0,y0,x1,y1);p.forEach(([o,k])=>q.addColorStop(o,k));return q};
function luzinha(x,y,r,cor,a){c.globalAlpha=a;const q=c.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,cor);q.addColorStop(.65,cor);q.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=q;c.beginPath();c.arc(x,y,r,0,7);c.fill();c.globalAlpha=1}
function brilho(x,y,r,cor,a){c.globalAlpha=a;const q=c.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,`rgba(${cor},1)`);q.addColorStop(.12,`rgba(${cor},.75)`);q.addColorStop(.4,`rgba(${cor},.22)`);q.addColorStop(1,`rgba(${cor},0)`);c.fillStyle=q;c.fillRect(x-r,y-r,2*r,2*r);c.globalAlpha=1}
const CORES=['#ffb25e','#ff6f7d','#7fd0ff','#ffe3a1','#b69bff'];
function bokeh(t,vel,y0,y1,n,sem){const r=sorteio(sem);c.save();c.globalCompositeOperation='lighter';for(let i=0;i<n;i++){const x0=r()*1500,y=y0+r()*(y1-y0),R=26+r()*62,k=.4+r()*.8,cor=CORES[r()*5|0];luzinha(((x0-t*vel*k)%1500+1500)%1500-200,y,R,cor,.2+.14*Math.sin(t+i))}c.restore()}
function chuva(t,a,n=130){const r=sorteio(5);c.strokeStyle='rgba(205,225,255,'+a+')';c.lineWidth=3;c.beginPath();for(let i=0;i<n;i++){const v=1500+r()*900,x=r()*1300-60,y=(r()*2100+t*v)%2100-90,l=40+r()*50;c.moveTo(x,y);c.lineTo(x-l*.16,y+l)}c.stroke()}
function gotas(t){const r=sorteio(9);for(let i=0;i<60;i++){const x=r()*W,y=(r()*1300+t*(6+r()*40))%1300,q=3+r()*7;c.fillStyle='rgba(220,235,255,.3)';c.beginPath();c.ellipse(x,y,q*.8,q,0,0,7);c.fill()}}
const FUNDOS={
 // interior do ônibus à noite, com a cidade passando nas janelas
 onibus(t,o={}){const v=o.parado?0:240;c.fillStyle=grad(0,0,0,1200,[0,'#101a3a'],[1,'#33305f']);c.fillRect(0,0,W,H);
  const r=sorteio(3);for(let i=0;i<14;i++){const w=110+r()*150,x=((r()*2100-t*v*.35)%2100+2100)%2100-300,h=300+r()*560;c.fillStyle='#161d3f';c.fillRect(x,1180-h,w,h);c.fillStyle='rgba(255,214,140,.5)';for(let a=0;a<h/60-1;a++)for(let b=0;b<w/42-1;b++)if((a*7+b*5+i)%4===0)c.fillRect(x+14+b*42,1200-h+a*60,18,26)}
  bokeh(t,v,500,1150,18,4);chuva(t,.2,70);gotas(t);
  c.fillStyle='#1b2140';c.fillRect(0,0,W,210);c.fillRect(0,1130,W,H);[0,520,1040].forEach(x=>{c.fillStyle='#232b52';c.fillRect(x-24,190,48,960)});c.fillStyle='#2e3868';c.fillRect(0,196,W,20);c.fillRect(0,1124,W,18);
  c.fillStyle='#ffe9bd';c.globalAlpha=.85;c.fillRect(120,96,320,16);c.fillRect(640,96,320,16);c.globalAlpha=1;
  c.fillStyle='#d8a44a';c.fillRect(0,300,W,13);[180,470,760].forEach((x,i)=>{const s=Math.sin(t*2+i)*.07*(v?1:.2);c.save();c.translate(x,306);c.rotate(s);c.fillStyle='#c9cbe0';c.fillRect(-5,0,10,90);c.strokeStyle='#e9ebff';c.lineWidth=11;c.beginPath();c.arc(0,125,34,0,7);c.stroke();c.restore()});
  if(!o.semBanco)[60,560].forEach((x,i)=>{c.fillStyle='#39477f';c.beginPath();c.roundRect(x,1010,420,900,60);c.fill();c.fillStyle='#4a5a9c';c.beginPath();c.roundRect(x+34,1050,352,380,46);c.fill();if(i===(o.sete??1)){c.fillStyle='#ffd27a';c.beginPath();c.arc(x+210,1130,46,0,7);c.fill();c.fillStyle='#2a2350';c.font='900 62px Montserrat';c.textAlign='center';c.fillText('7',x+210,1152)}})},
 // rua à noite com ponto de ônibus
 ponto(t,o={}){c.fillStyle=grad(0,0,0,1400,[0,'#0c1330'],[.7,'#2c3262'],[1,'#5a4b78']);c.fillRect(0,0,W,H);const r=sorteio(8);for(let i=0;i<9;i++){const w=130+r()*160,x=i*130-60,h=380+r()*560;c.fillStyle='#141b3c';c.fillRect(x,1330-h,w,h);c.fillStyle='rgba(255,210,130,.4)';for(let a=0;a<h/70-1;a++)for(let b=0;b<w/46-1;b++)if((a*3+b*5+i)%5===0)c.fillRect(x+16+b*46,1350-h+a*70,20,30)}
  bokeh(t,8,900,1300,12,11);c.fillStyle=grad(0,1320,0,H,[0,'#232a52'],[1,'#0e1330']);c.fillRect(0,1320,W,600);
  c.save();c.globalCompositeOperation='lighter';c.fillStyle=grad(830,470,830,1450,[0,'rgba(255,205,120,.42)'],[1,'rgba(255,205,120,0)']);c.beginPath();c.moveTo(790,470);c.lineTo(870,470);c.lineTo(1130,1450);c.lineTo(470,1450);c.fill();for(let i=0;i<7;i++){c.fillStyle='rgba(255,195,120,'+(.10-.01*i)+')';c.beginPath();c.ellipse(800+Math.sin(t*2+i)*10,1420+i*52,230-i*12,15,0,0,7);c.fill()}c.restore();
  c.fillStyle='#0d1229';c.fillRect(820,440,22,930);c.fillRect(740,430,110,18);c.fillStyle='#ffe6ae';c.beginPath();c.roundRect(738,446,92,24,12);c.fill();chuva(t,.32)},
 // quarto escuro com abajur
 quarto(t){c.fillStyle=grad(0,0,0,H,[0,'#241b3e'],[1,'#120d24']);c.fillRect(0,0,W,H);c.fillStyle='#111a3c';c.fillRect(110,330,420,620);c.save();c.beginPath();c.rect(110,330,420,620);c.clip();bokeh(t,10,600,940,14,21);chuva(t,.25,80);c.restore();c.fillStyle='#4a3a66';c.fillRect(310,330,16,620);c.strokeStyle='#4a3a66';c.lineWidth=22;c.strokeRect(110,330,420,620);
  c.save();c.globalCompositeOperation='lighter';brilho(860,900,800,'255,170,90',.45);c.restore();c.fillStyle='#ffcf8c';c.beginPath();c.moveTo(780,780);c.lineTo(940,780);c.lineTo(990,960);c.lineTo(730,960);c.fill();c.fillStyle='#5b3d3a';c.fillRect(850,960,22,190);c.fillStyle='#2f2347';c.fillRect(0,1150,W,H)},
 // manhã clara
 manha(t){c.fillStyle=grad(0,0,0,H,[0,'#ffb98a'],[.5,'#ffd9b0'],[1,'#f7a6a0']);c.fillRect(0,0,W,H);c.save();c.globalCompositeOperation='lighter';brilho(800,560,760,'255,240,195',.8);c.restore();const r=sorteio(8);for(let i=0;i<9;i++){const w=130+r()*160,x=i*130-60,h=280+r()*420;c.fillStyle='rgba(196,112,120,.5)';c.fillRect(x,1330-h,w,h)}c.fillStyle='#c97f86';c.fillRect(0,1320,W,600);bokeh(t,6,700,1300,10,31)}
};

/* ---------- personagens ---------- */
const tela=document.createElement('canvas');tela.width=W;tela.height=H;const tg=tela.getContext('2d');
const EXP={neutro:{b:0,i:0,o:1,m:0},triste:{b:6,i:-14,o:.82,m:-10},dormindo:{b:-6,i:-4,o:.06,m:9},surpreso:{b:-22,i:-4,o:1.22,m:4,a:.55},sorriso:{b:-5,i:-2,o:.9,m:16},serio:{b:8,i:9,o:.86,m:-2},choro:{b:4,i:-17,o:.75,m:-12,l:1},medo:{b:-15,i:-15,o:1.15,m:-6,a:.3}};
function boca(t,quem){const f=FALAS.find(f=>t>=f.ini&&t<=f.fim-.12);return f&&f.dono===quem?Math.abs(Math.sin(t*15)*.6+Math.sin(t*23.7)*.4):0}
function pessoa(t,p,luz){const q=QUEM[p.quem],e=EXP[p.exp||'neutro'],L=(p.olhar||0),fem=q.fem,fala=boca(t,p.quem),a=Math.max(fala,(e.a||0)*(fala?1:.8));
 g=tg;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,W,H);const s=p.s||1;g.translate(p.x??540,(p.y??880)+Math.sin(t*1.6+(p.x||0))*5);g.scale(s*(p.vira?-1:1),s);g.rotate((p.tomba||0)+Math.sin(t*.8+(p.x||0))*.008);g.lineCap='round';g.lineJoin='round';
 const lin=q.cabeloEsc;
 // cabelo de trás
 g.fillStyle=lin;if(fem){g.beginPath();g.moveTo(-205,-60);g.bezierCurveTo(-240,-320,240,-320,205,-60);const w=Math.sin(t*1.3)*8;if(q.curto){g.bezierCurveTo(238,90,215,170,170,205);g.lineTo(-170,205);g.bezierCurveTo(-215,170,-238,90,-205,-60)}else{g.bezierCurveTo(250,150,225+w,380,250+w,560);g.lineTo(-240+w,560);g.bezierCurveTo(-225+w,380,-250,150,-205,-60)}g.fill()}
 // corpo
 g.fillStyle=q.peleEsc;g.beginPath();g.moveTo(-62,130);g.lineTo(-68,330);g.lineTo(68,330);g.lineTo(62,130);g.fill();
 const om=fem?285:345;g.fillStyle=q.roupa;g.beginPath();g.moveTo(-80,282);g.bezierCurveTo(-160,322,-om,330,-om-20,480);g.lineTo(-om-50,2600);g.lineTo(om+50,2600);g.lineTo(om+20,480);g.bezierCurveTo(om,330,160,322,80,282);g.lineTo(0,430);g.fill();
 g.fillStyle=q.blusa;g.beginPath();g.moveTo(-80,284);g.lineTo(0,470);g.lineTo(80,284);g.lineTo(62,262);g.quadraticCurveTo(0,350,-62,262);g.fill();
 g.fillStyle=q.roupaEsc;[-1,1].forEach(k=>{g.beginPath();g.moveTo(k*82,276);g.lineTo(k*168,350);g.lineTo(k*120,440);g.lineTo(k*150,470);g.lineTo(0,860);g.lineTo(k*2,470);g.fill()});
 g.strokeStyle=q.roupaEsc;g.lineWidth=7;g.beginPath();g.moveTo(0,840);g.lineTo(0,2600);g.moveTo(-om+50,560);g.quadraticCurveTo(-om+80,800,-om+45,1200);g.moveTo(om-50,560);g.quadraticCurveTo(om-80,800,om-45,1200);g.stroke();
 // sombra do queixo
 g.fillStyle='rgba(90,40,60,.28)';g.beginPath();g.moveTo(-64,170);g.quadraticCurveTo(0,300,64,170);g.lineTo(64,215);g.quadraticCurveTo(0,330,-64,215);g.fill();
 // orelhas e rosto
 g.fillStyle=q.peleEsc;[-1,1].forEach(k=>{elip(k*172-L*10,40,24,42);g.fill()});
 g.fillStyle=q.pele;g.beginPath();g.moveTo(-172,-40);g.bezierCurveTo(-180,-260,180,-260,172,-40);if(fem){g.bezierCurveTo(174,80,122,168,28+L*6,216);g.quadraticCurveTo(L*6,228,-28+L*6,216);g.bezierCurveTo(-122,168,-174,80,-172,-40)}else{g.bezierCurveTo(174,90,150,150,52+L*6,220);g.quadraticCurveTo(L*6,236,-52+L*6,220);g.bezierCurveTo(-150,150,-174,90,-172,-40)}g.fill();
 const d=L*22; // o rosto vira deslocando os traços
 g.fillStyle='rgba(255,110,110,'+(fem?.24:.12)+')';[-1,1].forEach(k=>{elip(k*98+d,88,36,19);g.fill()});
 // olhos
 const pis=((t+(q.pisca||0))%3.7)<.12?.08:1,ab=e.o*pis;
 [-1,1].forEach(k=>{const x=k*78+d,y=28,lw=(k*L>0?.9:1),rx=(fem?45:40)*lw,ry=(fem?31:23)*ab;
  g.save();g.beginPath();g.moveTo(x-rx,y+4);g.quadraticCurveTo(x-rx*.2,y-ry*1.55,x+rx,y-(k>0?6:-2)*ab);g.quadraticCurveTo(x+rx*.1,y+ry*1.35,x-rx,y+4);g.fillStyle='#fffaf6';g.fill();g.clip();
  const ix=x+L*11,iy=y-2,R=fem?27:23;const ir=g.createRadialGradient(ix,iy+9,3,ix,iy,R);ir.addColorStop(0,q.olhoClaro);ir.addColorStop(.75,q.olho);ir.addColorStop(1,'#1c1018');g.fillStyle=ir;elip(ix,iy,R,R*1.08);g.fill();g.fillStyle='#120a12';elip(ix,iy,R*.42,R*.46);g.fill();g.fillStyle='#fff';elip(ix-9,iy-10,8,9);g.fill();elip(ix+9,iy+9,4,4);g.fill();if(e.l){g.fillStyle='rgba(190,230,255,.65)';elip(x,y+ry*.8,rx,8);g.fill()}g.restore();
  g.strokeStyle='#2a1620';g.lineWidth=fem?9:7;g.beginPath();g.moveTo(x-rx-(k<0&&fem?8:0),y+(k<0?-2:4));g.quadraticCurveTo(x-rx*.2,y-ry*1.55,x+rx+(k>0&&fem?8:0),y-(k>0?6:-2)*ab);g.stroke();
  g.strokeStyle='rgba(120,60,60,.45)';g.lineWidth=4;g.beginPath();g.moveTo(x-rx*.75,y-ry-12);g.quadraticCurveTo(x,y-ry-25,x+rx*.75,y-ry-13);g.stroke();
  // sobrancelha
  g.strokeStyle=q.cabeloEsc;g.lineWidth=fem?10:15;g.beginPath();g.moveTo(x-k*44,y-68+e.b+e.i);g.quadraticCurveTo(x+k*2,y-84+e.b+e.i*.1,x+k*50,y-64+e.b-e.i*.55);g.stroke();
  if(e.l){const u=((t*.55+(k>0?.4:0))%1);g.fillStyle='rgba(200,235,255,.9)';elip(x+k*8,y+34+u*130,8,12);g.fill();g.fillStyle='rgba(200,235,255,.35)';g.fillRect(x+k*8-4,y+30,8,u*130)}});
 // nariz e boca
 g.strokeStyle=q.peleEsc;g.lineWidth=6;g.beginPath();g.moveTo(d*1.35+7,64);g.quadraticCurveTo(d*1.35+18,98,d*1.35-2,104);g.stroke();
 const bx=d*1.15,by=152;if(a>.12){g.fillStyle='#6d1f2c';elip(bx,by+4,24+a*7,6+a*19);g.fill();g.fillStyle='#ef8b8f';elip(bx,by+7+a*12,15,5+a*5);g.fill();g.strokeStyle=q.labio;g.lineWidth=6;elip(bx,by+4,24+a*7,6+a*19);g.stroke()}
 else{g.strokeStyle=q.labio;g.lineWidth=fem?9:7;g.beginPath();g.moveTo(bx-32,by-e.m*.35);g.quadraticCurveTo(bx,by+e.m,bx+32,by-e.m*.35);g.stroke();if(fem){g.fillStyle='rgba(225,90,110,.4)';elip(bx,by+e.m*.4+9,17,6);g.fill()}}
 // cabelo da frente
 g.fillStyle=q.cabelo;g.beginPath();if(fem){g.moveTo(-200,120);g.bezierCurveTo(-235,-60,-215,-285,0,-290);g.bezierCurveTo(215,-285,235,-60,200,120);g.bezierCurveTo(180,60,186,-20,150,-90);g.bezierCurveTo(110,-60,40,-70,8,-150);g.bezierCurveTo(-30,-70,-100,-50,-150,-70);g.bezierCurveTo(-180,-10,-176,60,-200,120)}
 else{g.moveTo(-186,30);g.bezierCurveTo(-225,-120,-205,-300,-20,-300);g.bezierCurveTo(60,-330,215,-270,190,30);g.bezierCurveTo(180,-20,172,-60,150,-100);g.lineTo(112,-52);g.lineTo(82,-112);g.lineTo(34,-44);g.lineTo(2,-118);g.lineTo(-58,-40);g.lineTo(-84,-108);g.lineTo(-138,-52);g.bezierCurveTo(-170,-60,-178,-10,-186,30)}g.fill();
 g.strokeStyle=q.brilho;g.lineWidth=13;g.globalAlpha=.55;g.beginPath();g.moveTo(-120,-190);g.quadraticCurveTo(-20,-262,95,-215);g.stroke();g.globalAlpha=1;
 if(q.presilha){g.fillStyle=q.presilha;g.beginPath();g.roundRect(110,-120,62,18,9);g.fill()}
 if(q.quepe){g.fillStyle=q.quepe;g.beginPath();g.moveTo(-205,-150);g.bezierCurveTo(-215,-360,215,-360,205,-150);g.quadraticCurveTo(0,-212,-205,-150);g.fill();g.fillStyle='#141b38';g.beginPath();g.moveTo(-190,-164);g.quadraticCurveTo(0,-235,190,-164);g.quadraticCurveTo(120,-96,0,-104);g.quadraticCurveTo(-120,-96,-190,-164);g.fill();g.fillStyle='#ffd27a';elip(0,-248,24,24);g.fill()}
 // luz do ambiente sobre o personagem
 g.setTransform(1,0,0,1,0,0);g.globalCompositeOperation='source-atop';const l=luz||['rgba(40,50,130,.42)','rgba(255,170,100,.22)'];const k=g.createLinearGradient(0,0,W,0);k.addColorStop(0,l[0]);k.addColorStop(.55,'rgba(40,30,80,.12)');k.addColorStop(1,l[1]);g.fillStyle=k;g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over';
 c.globalAlpha=p.a??1;c.drawImage(tela,0,0);c.globalAlpha=1;g=c}

/* ---------- objetos em destaque ---------- */
const OBJ={
 // caderno com desenhos a lápis; pag: 'rostos' ou 'maos'
 caderno(t,o){c.save();c.translate(540,840+Math.sin(t*1.2)*6);c.rotate(-.04);c.shadowColor='rgba(0,0,0,.6)';c.shadowBlur=60;c.fillStyle='#6b3b2e';c.beginPath();c.roundRect(-440,-430,880,860,26);c.fill();c.shadowBlur=0;c.fillStyle='#f6ecd8';c.fillRect(-412,-404,824,808);c.fillStyle='rgba(120,80,60,.25)';c.fillRect(-6,-404,12,808);c.strokeStyle='#5a4a4a';c.lineCap='round';
  const u=cl(o.u*1.5);const traco=(pts,w=5)=>{c.lineWidth=w;const n=Math.max(2,Math.ceil(pts.length*u));c.beginPath();pts.slice(0,n).forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.stroke()};const arco=(x,y,a,b,i=0,f=6.3)=>[...Array(41)].map((_,k)=>{const q=i+(f-i)*k/40;return[x+Math.cos(q)*a,y+Math.sin(q)*b]});
  const lapis=(f,a)=>{c.save();c.beginPath();c.rect(-412,-404,824,808);c.clip();c.globalCompositeOperation='multiply';c.filter='grayscale(1) sepia(.35) contrast(1.25) brightness(1.45)';f(a);c.filter='none';c.restore()},limpa=['rgba(0,0,0,0)','rgba(0,0,0,0)'];
  const ret=(q,x,y,z,exp,at,olhar)=>{const v=cl(u*3-at);if(v<=0)return;c.save();c.translate(x-540*z,y-840*z);c.scale(z,z);pessoa(0,{quem:q,x:540,y:840,s:1,exp,olhar,a:v},limpa);c.restore()};
  if(o.pag==='maos'){lapis(()=>{ret(o.a,-150,-160,.62,'sorriso',0,.8);ret(o.b,165,-185,.62,'sorriso',.5,-.8)});c.fillStyle='#f6ecd8';c.fillRect(-412,96,824,308);lapis(()=>{c.globalAlpha=cl(u*3-1);c.translate(-540*.5,170-860*.5);c.scale(.5,.5);c.filter='grayscale(1) contrast(1.15)';OBJ.maos(9,{a:o.a,b:o.b,u:1,semBrilho:1})});c.fillStyle='rgba(70,52,52,'+cl(u*3-1.4)+')';c.font='italic 800 44px Montserrat';c.textAlign='center';c.fillText('Ela prometeu que nunca',0,312);c.fillText('ia me esquecer.',0,366)}
  else if(o.pag==='fechado'){c.fillStyle='#7c4636';c.fillRect(-440,-430,880,860);c.fillStyle='#5a3026';c.fillRect(-440,-430,70,860);c.strokeStyle='#ffd27a';c.lineWidth=8;c.strokeRect(-330,-380,720,760);c.fillStyle='#ffd27a';c.font='900 250px Montserrat';c.textAlign='center';c.fillText('7',30,90)}
  else{[[-206,-202,'sorriso',0],[206,-202,'dormindo',.45],[-206,202,'sorriso',.9],[206,202,'neutro',1.35]].forEach(([x,y,e,at],i)=>{c.save();c.beginPath();c.rect(x-196,y-192,392,384);c.clip();lapis(()=>ret(o.a,x,y+20,.66,e,at,[.7,0,-.7,.3][i]));c.restore()})}c.restore()},
 // espelho do ônibus com um olhar refletido
 espelho(t,o){c.save();c.shadowColor='rgba(0,0,0,.7)';c.shadowBlur=50;c.fillStyle='#0f1530';c.beginPath();c.roundRect(90,470,900,430,120);c.fill();c.shadowBlur=0;c.beginPath();c.roundRect(118,498,844,374,98);c.clip();FUNDOS.onibus(t,{semBanco:1});pessoa(t,{quem:o.quem,x:540,y:660,s:1.05,exp:o.exp||'triste'});c.fillStyle='rgba(190,215,255,.13)';c.beginPath();c.moveTo(200,470);c.lineTo(400,470);c.lineTo(250,900);c.lineTo(50,900);c.fill();c.restore()},
 // duas mãos se aproximando
 maos(t,o){const u=ease(o.u*1.2),ap=150*(1-u);c.save();c.translate(540,860);[[-1,o.a],[1,o.b]].forEach(([k,q])=>{const p=QUEM[q];c.save();c.scale(k,1);c.translate(ap+(k>0?-34:0),k>0?-26:14);c.rotate(-.1);c.fillStyle=p.roupa;c.beginPath();c.roundRect(200,-96,520,196,40);c.fill();c.fillStyle=p.roupaEsc;c.fillRect(200,-96,44,196);c.fillStyle=p.pele;c.strokeStyle=p.peleEsc;c.lineWidth=5;c.beginPath();c.roundRect(40,-76,190,152,56);c.fill();c.stroke();[-54,-20,14,48].forEach((y,i)=>{c.beginPath();c.roundRect(-78+Math.abs(i-1.5)*12,y-17,170,34,17);c.fill();c.stroke()});c.beginPath();c.save();c.translate(110,-70);c.rotate(-.7);c.roundRect(-110,-20,130,42,21);c.fill();c.stroke();c.restore();c.restore()});c.restore();if(u>.8&&!o.semBrilho){c.save();c.globalCompositeOperation='lighter';brilho(540,860,620,'255,190,120',(u-.8)*2.4);c.restore()}},
 // volante com faróis vindo
 volante(t,o){c.fillStyle='#070a18';c.fillRect(0,0,W,H);const u=cl(o.u*1.1);chuva(t,.35);c.save();c.globalCompositeOperation='lighter';[-1,1].forEach(k=>brilho(540+k*(70+u*200),640-u*40,200+u*620,'255,240,205',.6+.4*u));c.restore();c.save();c.translate(540,1290);c.rotate(-u*u*1.5);c.strokeStyle='#161a2c';c.lineWidth=66;c.beginPath();c.arc(0,0,370,0,7);c.stroke();c.strokeStyle='#39406a';c.lineWidth=10;c.beginPath();c.arc(0,0,350,0,7);c.stroke();c.strokeStyle='#161a2c';c.lineWidth=54;[-.2,3.34,1.57].forEach(a=>{c.beginPath();c.moveTo(0,0);c.lineTo(Math.cos(a)*350,Math.sin(a)*350);c.stroke()});c.fillStyle='#1f2542';c.beginPath();c.arc(0,0,96,0,7);c.fill();c.restore();if(u>.93){c.fillStyle='rgba(255,255,255,'+(u-.93)*13+')';c.fillRect(0,0,W,H)}},
 // xícara de café
 cafe(t){c.save();c.translate(540,930);c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=40;c.fillStyle='#fff3e2';c.beginPath();c.moveTo(-150,-120);c.lineTo(-112,170);c.quadraticCurveTo(0,205,112,170);c.lineTo(150,-120);c.fill();c.shadowBlur=0;c.fillStyle='#c4694a';c.fillRect(-138,-30,276,110);c.fillStyle='#4b2a1c';c.beginPath();c.ellipse(0,-120,150,34,0,0,7);c.fill();c.strokeStyle='rgba(255,255,255,.5)';c.lineWidth=12;c.lineCap='round';[-50,0,50].forEach((x,i)=>{c.beginPath();for(let k=0;k<20;k++)c.lineTo(x+Math.sin(k*.5+t*3+i)*16,-170-k*11);c.stroke()});c.restore()}
};

/* ---------- textos ---------- */
function legenda(t){const f=FALAS.find((f,i)=>(i===0||t>=f.ini-.05)&&t<(FALAS[i+1]?.ini??f.fim+.3)-.05);if(!f)return;
 if(!f.blocos){const p=f.texto.split(' ');f.blocos=[];let b=[];p.forEach((w,i)=>{b.push(w);const l=b.join(' ').length;if((l>=17&&w.length>3)||l>=25||/[.!?…]$/.test(w)&&l>7||i===p.length-1){f.blocos.push(b.join(' '));b=[]}});if(f.blocos.length>1&&f.blocos.at(-1).length<8){const u=f.blocos.pop();f.blocos[f.blocos.length-1]+=' '+u}const n=f.blocos.map(b=>b.length+4),T=n.reduce((a,b)=>a+b);let q=f.ini;f.tb=n.map(k=>{const r=q;q+=(f.fim-f.ini)*k/T;return r})}
 let i=f.tb.findLastIndex(q=>t>=q-.04);i=Math.max(0,i);const tx=f.blocos[i],k=back((t-f.tb[i]+.04)/.22);c.font='900 74px Montserrat';const ls=[];let l='';tx.split(' ').forEach(w=>{if(c.measureText(l+' '+w).width>820&&l){ls.push(l);l=w}else l=l?l+' '+w:w});ls.push(l);
 c.save();c.translate(510,1400-(ls.length-1)*42);c.scale(.86+.14*k,.86+.14*k);c.textAlign='center';c.lineJoin='round';ls.forEach((s,j)=>{c.lineWidth=20;c.strokeStyle='rgba(8,6,22,.92)';c.strokeText(s,0,j*86);c.fillStyle=f.pensa?'#fff':VOZ[f.voz]||'#fff';c.fillText(s,0,j*86)});c.restore()}
function moldura(t){const v=c.createRadialGradient(540,860,500,540,900,1250);v.addColorStop(0,'rgba(0,0,0,0)');v.addColorStop(1,'rgba(4,3,16,.8)');c.fillStyle=v;c.fillRect(0,0,W,H);c.fillStyle=grad(0,1150,0,H,[0,'rgba(6,4,20,0)'],[1,'rgba(6,4,20,.9)']);c.fillRect(0,1150,W,H-1150);
 const tag=ROT.serie.toUpperCase()+'  •  PARTE '+ROT.parte;c.font='800 38px Montserrat';const w=c.measureText(tag).width+56;c.fillStyle='rgba(10,8,28,.72)';c.beginPath();c.roundRect(510-w/2,246,w,68,34);c.fill();c.fillStyle='#ffd27a';c.textAlign='center';c.fillText(tag,510,294)}
function final(t){const t0=FALAS.at(-1).fim+.25,u=rg(t,t0,t0+.35);if(u<=0)return;c.fillStyle='rgba(6,4,20,'+.8*u+')';c.fillRect(0,0,W,H);const ult=ROT.parte===ROT.de,k=back((t-t0)/.45);c.save();c.globalAlpha=u;c.translate(510,820);c.scale(.8+.2*k,.8+.2*k);c.textAlign='center';c.fillStyle='#ffd27a';c.font='900 '+(ult?132:128)+'px Montserrat';c.fillText(ult?'FIM':'CONTINUA',0,0);c.fillStyle='#fff';c.font='800 58px Montserrat';let l='',y=110;ROT.fim.split(' ').forEach(w=>{if(c.measureText(l+' '+w).width>780){c.fillText(l,0,y);y+=74;l=w}else l=l?l+' '+w:w});c.fillText(l,0,y);c.restore()}
window.draw=t=>{let i=CENAS.findLastIndex(s=>t>=FALAS[s.f].ini-(s.f?.18:9));i=Math.max(0,i);const s=CENAS[i],a=s.f?FALAS[s.f].ini-.18:0,b=CENAS[i+1]?FALAS[CENAS[i+1].f].ini-.18:window.DUR,u=cl((t-a)/(b-a));
 c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;const m=s.cam||[1,1.08,0,0],z=m[0]+(m[1]-m[0])*(u*.7+ease(u)*.3),tr=s.treme?Math.sin(t*50)*s.treme*u:0;
 c.save();c.translate(540+(m[2]||0)*u+tr,900+(m[3]||0)*u);c.scale(z,z);c.translate(-540,-900);FUNDOS[s.fundo](t,s.of||{});(s.gente||[]).forEach(p=>pessoa(t,p,s.luz));if(s.obj){if(!s.semEscurecer){c.fillStyle='rgba(8,6,24,.5)';c.fillRect(-300,-300,1700,2600)}OBJ[s.obj.tipo](t,{...s.obj,u})}if(s.chuva)chuva(t,s.chuva);c.restore();
 moldura(t);const f=1-cl((t-a)/.16);if(f>0&&i){c.fillStyle='rgba(255,240,225,'+f*.35+')';c.fillRect(0,0,W,H)}legenda(t);final(t)};
