// Ajudantes de desenho: tela 1080x1920. Cada vídeo define window.draw(t) no próprio cena.js.
// window.FALAS = [{ini,fim,texto}] traz os tempos reais da narração. cenaT(t, marcos) converte o
// tempo real para o tempo da cena, para cada marco cair no começo da fala certa.

const c=document.getElementById('c').getContext('2d'),W=1080,H=1920,PI=Math.PI;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ease=x=>{x=cl(x);return x*x*(3-2*x)},back=x=>{x=cl(x);return 1+2.4*Math.pow(x-1,3)+1.4*Math.pow(x-1,2)},rg=(t,a,b)=>ease((t-a)/(b-a)),win=(t,a,b,f=.35)=>rg(t,a,a+f)*(1-rg(t,b-f,b));
let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const bub=[...Array(46)].map(()=>({x:rnd()*W,y:rnd()*H,r:3+rnd()*13,s:50+rnd()*130,p:rnd()*6})),weed=[...Array(13)].map((_,i)=>({x:i*92-20+rnd()*50,h:160+rnd()*260,p:rnd()*6}));
const BPM=.6;const pulse=t=>{const p=(t%BPM)/BPM;return Math.exp(-p*7)+.6*Math.exp(-Math.abs(p-.28)*16)};
function heart(x,y,s,col,glow){c.save();c.translate(x,y);c.scale(s,s);c.shadowColor=glow||col;c.shadowBlur=40;c.fillStyle=col;c.beginPath();c.moveTo(0,.9);c.bezierCurveTo(-1.5,-.1,-.95,-1.15,0,-.45);c.bezierCurveTo(.95,-1.15,1.5,-.1,0,.9);c.fill();c.restore()}
function text(lines,y,a,t0,t,size=92){lines.forEach((l,i)=>{const k=back((t-t0-i*.13)/.4);if(t<t0+i*.13)return;const [s,col,z]=Array.isArray(l)?l:[l];const f=(z||size);c.save();c.globalAlpha=a*cl((t-t0-i*.13)/.15);c.font=`900 ${f}px Montserrat`;c.textAlign='center';c.lineJoin='round';let yy=y;for(let j=0;j<=i;j++){const q=Array.isArray(lines[j])?lines[j][2]||size:size;yy+=j?q*1.08:0}
 c.translate(W/2-20,yy);c.scale(.8+.2*k,.8+.2*k);c.strokeStyle='rgba(3,22,38,.85)';c.lineWidth=18;c.strokeText(s,0,0);c.fillStyle=col||'#fff';c.fillText(s,0,0);c.restore()})}
function bg(t){const g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'#0f7f94');g.addColorStop(.45,'#0a4a6b');g.addColorStop(1,'#04182f');c.fillStyle=g;c.fillRect(0,0,W,H);
 c.save();c.globalCompositeOperation='lighter';for(let i=0;i<6;i++){const x=120+i*190+Math.sin(t*.4+i)*50,r=c.createLinearGradient(0,0,0,1300);r.addColorStop(0,'rgba(140,235,230,.13)');r.addColorStop(1,'rgba(140,235,230,0)');c.fillStyle=r;c.beginPath();c.moveTo(x,-10);c.lineTo(x+90,-10);c.lineTo(x-120,1300);c.lineTo(x-360,1300);c.fill()}c.restore();
 c.fillStyle='#062338';c.beginPath();c.moveTo(0,H);for(let x=0;x<=W;x+=20)c.lineTo(x,1735+Math.sin(x*.006)*38+Math.sin(x*.017)*14);c.lineTo(W,H);c.fill();
 weed.forEach((w,i)=>{c.strokeStyle=i%2?'#0d5a5c':'#0a4650';c.lineWidth=20;c.lineCap='round';c.beginPath();c.moveTo(w.x,1800);const s=Math.sin(t*1.1+w.p)*34;c.bezierCurveTo(w.x,1800-w.h*.4,w.x+s,1800-w.h*.6,w.x+s*1.5,1800-w.h);c.stroke()});
 bub.forEach(b=>{const y=((b.y-b.s*t)%H+H)%H,x=b.x+Math.sin(t*1.5+b.p)*14;c.strokeStyle='rgba(200,250,255,.35)';c.lineWidth=2.5;c.beginPath();c.arc(x,y,b.r,0,7);c.stroke();c.fillStyle='rgba(255,255,255,.35)';c.beginPath();c.arc(x-b.r*.3,y-b.r*.3,b.r*.22,0,7);c.fill()})}

function cenaT(t,m){const F=window.FALAS,r=F.map((f,i)=>i?f.ini-.12:0).concat(window.DUR);for(let i=0;i<F.length;i++)if(t<r[i+1]||i===F.length-1)return m[i]+(t-r[i])/(r[i+1]-r[i])*(m[i+1]-m[i])}
