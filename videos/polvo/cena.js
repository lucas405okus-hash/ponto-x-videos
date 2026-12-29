// polvo original: m = quanto está nadando, hearts/blue/nerv = o que aparece dentro
function octo(t,o){const {x,y,s,m,tilt,hearts,blue,nerv,stop}=o;c.save();c.translate(x,y+Math.sin(t*1.7)*14);c.rotate(tilt);c.scale(s,s);
 const arms=[...Array(8)].map((_,i)=>{const k=(i-3.5)/3.5,pts=[];const base=PI/2-k*(1.18-.9*m);let px=k*118,py=118,a=base;for(let j=0;j<=40;j++){const u=j/40;pts.push([px,py,34*(1-u)+7]);const curl=(-k*2.1*(1-m))*u*u*.11;a+=curl+Math.sin(t*(2.3+m*2.5)-u*5+i*1.3)*.035*(1-m*.4);px+=Math.cos(a)*(10.5+m*2);py+=Math.sin(a)*(10.5+m*2)}return pts});
 [0,7,1,6,2,5,3,4].forEach(i=>{const p=arms[i],inner=i>1&&i<6,L=['#c8462f','#e25a3c'][+inner];
  c.fillStyle='#8f2c26';p.forEach(q=>{c.beginPath();c.arc(q[0],q[1]+4,q[2]+4,0,7);c.fill()});c.fillStyle=L;p.forEach(q=>{c.beginPath();c.arc(q[0],q[1],q[2],0,7);c.fill()});
  c.fillStyle='#ffc3a0';p.forEach((q,j)=>{if(j%4===2&&j<38){c.beginPath();c.arc(q[0]+(i<4?q[2]*.5:-q[2]*.5),q[1],q[2]*.26,0,7);c.fill()}});
  if(blue>0){c.save();c.globalAlpha=blue;c.strokeStyle='#35c8ff';c.shadowColor='#35c8ff';c.shadowBlur=22;c.lineWidth=9;c.setLineDash([34,26]);c.lineDashOffset=-t*150;c.beginPath();p.slice(0,36).forEach((q,j)=>j?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.stroke();c.restore()}
  if(nerv>0){c.save();c.globalAlpha=nerv;c.shadowColor='#ffe45c';c.shadowBlur=24;p.forEach((q,j)=>{if(j%3)return;const f=.35+.65*Math.max(0,Math.sin(t*7-j*.45+i*1.7));c.fillStyle=`rgba(255,232,110,${f})`;c.beginPath();c.arc(q[0],q[1],5+7*f,0,7);c.fill();if(j+3<=40){c.strokeStyle=`rgba(255,232,110,${f*.6})`;c.lineWidth=3;c.beginPath();c.moveTo(q[0],q[1]);c.lineTo(p[j+3][0],p[j+3][1]);c.stroke()}});c.restore()}});
 const br=1+Math.sin(t*2)*.012,g=c.createRadialGradient(-70,-190,30,0,-60,360);g.addColorStop(0,'#ff9a6b');g.addColorStop(.5,'#ea603f');g.addColorStop(1,'#b83a2c');
 const head=()=>{c.beginPath();c.moveTo(-150,120);c.bezierCurveTo(-190,40,-150,0,-190*br,-110);c.bezierCurveTo(-250,-330-m*50,-95,-430-m*70,0,-430-m*70);c.bezierCurveTo(95,-430-m*70,250,-330-m*50,190*br,-110);c.bezierCurveTo(150,0,190,40,150,120);c.bezierCurveTo(90,178,-90,178,-150,120)};
 head();c.fillStyle=g;c.fill();c.lineWidth=7;c.strokeStyle='#8f2c26';c.stroke();
 c.fillStyle='rgba(255,205,160,.45)';[[-105,-300,22],[-60,-355,13],[100,-320,17],[135,-250,11],[-150,-215,12],[62,-375,10]].forEach(q=>{c.beginPath();c.arc(q[0],q[1],q[2],0,7);c.fill()});
 if(hearts+blue+nerv>0){c.save();head();c.clip();c.globalAlpha=.42*Math.max(hearts,blue*.8,nerv*.5);const dg=c.createLinearGradient(0,-520,0,-60);dg.addColorStop(0,'#3a0d22');dg.addColorStop(.7,'#3a0d22');dg.addColorStop(1,'rgba(58,13,34,0)');c.fillStyle=dg;c.fillRect(-300,-520,600,460);c.restore()}
 if(hearts>0){const p=pulse(t);c.save();c.globalAlpha=hearts;const h=(i,x,y,z)=>{const st=stop*(i===2),k=back((t-o.ht-i*.35)/.4);if(t>o.ht+i*.35)heart(x,y,z*k*(1+.16*p*(1-st)),st>.5?'#8a93a8':i===2?'#ff4f6d':'#5fd4ff',st>.5?'#445':undefined)};h(0,-108,-190,42);h(1,108,-190,42);h(2,0,-265,66);
  if(stop>.5){c.fillStyle='#fff';c.fillRect(-20,-288,13,44);c.fillRect(7,-288,13,44)}c.restore()}
 if(blue>0){c.save();c.globalAlpha=blue;c.fillStyle='#35c8ff';c.shadowColor='#35c8ff';c.shadowBlur=40;const z=1+.08*pulse(t);c.translate(0,-250);c.scale(z,z);c.beginPath();c.moveTo(0,-105);c.bezierCurveTo(22,-50,66,-15,66,28);c.arc(0,28,66,0,PI);c.bezierCurveTo(-66,-15,-22,-50,0,-105);c.fill();c.shadowBlur=0;c.fillStyle='#04304a';c.font='900 62px Montserrat';c.textAlign='center';c.fillText('Cu',0,52);c.restore()}
 [-1,1].forEach(k=>{const ex=k*84,ey=-8,bl=(t%3.3)<.13?.1:1;c.save();c.translate(ex,ey);c.scale(1,bl);c.fillStyle='#fff4dc';c.beginPath();c.ellipse(0,0,52,56,0,0,7);c.fill();c.fillStyle='#1b1030';c.beginPath();c.roundRect(-34+Math.sin(t*.9)*7,-15,68,30,15);c.fill();c.fillStyle='#fff';c.beginPath();c.arc(-14+Math.sin(t*.9)*7,-7,7,0,7);c.fill();c.restore()});
 c.strokeStyle='#7c2320';c.lineWidth=8;c.lineCap='round';c.beginPath();c.arc(0,62,30,.25,PI-.25);c.stroke();c.restore()}
const MARCOS=[0,3.4,6,8.6,12.1,14.4,17.1,19.4,24.4,28.2];
window.draw=real=>{const t=cenaT(real,MARCOS);bg(t);const sw=rg(t,8.8,9.6)*(1-rg(t,12,12.7)),q=(t-9)/3;
 octo(t,{x:530+Math.sin(cl(q)*2*PI)*190*sw,y:1130+(70-70*Math.sin(cl(q)*PI))*sw+30*sw,s:1.02-.1*sw+.1*Math.exp(-t*3)+.06*rg(t,19.4,20)*(1-rg(t,24,24.6)),m:sw,tilt:Math.sin(cl(q)*2*PI+.6)*.45*sw,
  hearts:win(t,1.0,14.4)+win(t,24.5,29.5),ht:t>20?24.6:1.1,stop:sw>.3?1:0,blue:win(t,14.5,19.4),nerv:win(t,19.5,24.4)});
 text(['Este animal tem',['3 CORAÇÕES','#ffd84d',134]],330,1-rg(t,3.1,3.4),-.5,t);
 text([['Dois','#5fd4ff',120],'levam sangue','às brânquias'],300,win(t,3.3,6,.25),3.5,t,84);
 text([['O maior','#ff6d86',120],'cuida do resto','do corpo'],300,win(t,5.9,8.6,.25),6.05,t,84);
 text(['E ele PARA','de bater quando',['o polvo NADA','#ffd84d',112]],300,win(t,8.5,12.1,.25),8.75,t,84);
 text(['Por isso ele','prefere',['RASTEJAR','#ffd84d',124]],300,win(t,12,14.5,.25),12.2,t,88);
 text(['O sangue dele é',['AZUL','#4fd0ff',190]],320,win(t,14.4,17.1,.25),14.6,t);
 text(['Tem cobre no',['lugar do ferro','#4fd0ff',104]],350,win(t,17,19.5,.25),17.2,t,92);
 text([['2 em cada 3','#ffe45c',122],'neurônios ficam',['nos BRAÇOS','#ffe45c',112]],300,win(t,19.4,24.5,.25),19.6,t,88);
 text(['Qual te','surpreendeu mais?',['Comenta aí!','#ffd84d',116]],310,rg(t,24.4,24.6),24.6,t,86);
};
